import * as cdk from "aws-cdk-lib";
import * as lambda from "aws-cdk-lib/aws-lambda";
import * as apigateway from "aws-cdk-lib/aws-apigateway";
import * as dynamodb from "aws-cdk-lib/aws-dynamodb";
import * as s3 from "aws-cdk-lib/aws-s3";
import * as ssm from "aws-cdk-lib/aws-ssm";
import { Construct } from "constructs";
import * as path from "path";

export class CufflinkOracleStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props?: cdk.StackProps) {
    super(scope, id, props);

    // S3 bucket for cufflink catalog images
    const catalogBucket = new s3.Bucket(this, "CufflinkCatalogBucket", {
      bucketName: cdk.PhysicalName.GENERATE_IF_NEEDED,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
      autoDeleteObjects: true,
    });

    // DynamoDB table — the Latent Space Thought Notebook
    const thoughtNotebook = new dynamodb.Table(
      this,
      "CufflinkThoughtNotebook",
      {
        partitionKey: { name: "user_id", type: dynamodb.AttributeType.STRING },
        sortKey: { name: "date", type: dynamodb.AttributeType.STRING },
        billingMode: dynamodb.BillingMode.PAY_PER_REQUEST,
        removalPolicy: cdk.RemovalPolicy.DESTROY,
        timeToLiveAttribute: "ttl",
      }
    );

    // Gemini API key stored in SSM Parameter Store (not in plaintext in CloudFormation).
    // Create this parameter before deploying:
    //   aws ssm put-parameter --name /cufflink-oracle/gemini-api-key \
    //     --type SecureString --value "your-gemini-api-key"
    const geminiApiKeyParam = ssm.StringParameter.fromSecureStringParameterAttributes(
      this,
      "GeminiApiKey",
      { parameterName: "/cufflink-oracle/gemini-api-key" }
    );

    // Lambda function — The Oracle
    // Uses Code.fromAsset with local bundling (no Docker required)
    const lambdaDir = path.join(__dirname, "../../lambda");
    const oracleFunction = new lambda.Function(this, "CufflinkOracleFunction", {
      runtime: lambda.Runtime.PYTHON_3_12,
      handler: "handler.lambda_handler",
      code: lambda.Code.fromAsset(lambdaDir, {
        bundling: {
          image: lambda.Runtime.PYTHON_3_12.bundlingImage,
          local: {
            tryBundle(outputDir: string) {
              const { execSync } = require("child_process");
              execSync(
                `cp -r ${lambdaDir}/*.py ${outputDir} && python3 -m pip install -r ${lambdaDir}/requirements.txt -t ${outputDir} --platform manylinux2014_x86_64 --python-version 3.12 --only-binary=:all: -q`
              );
              return true;
            },
          },
        },
      }),
      timeout: cdk.Duration.seconds(60),
      memorySize: 512,
      environment: {
        GEMINI_API_KEY_PARAM_NAME: "/cufflink-oracle/gemini-api-key",
        CATALOG_BUCKET: catalogBucket.bucketName,
        THOUGHT_NOTEBOOK_TABLE: thoughtNotebook.tableName,
      },
    });

    // Grant permissions
    geminiApiKeyParam.grantRead(oracleFunction);
    catalogBucket.grantRead(oracleFunction);
    thoughtNotebook.grantReadWriteData(oracleFunction);

    // API Gateway
    const api = new apigateway.RestApi(this, "CufflinkOracleApi", {
      restApiName: "Cufflink Oracle API",
      description:
        "The Sartorial Astrologer — cosmic cufflink selection guidance",
      defaultCorsPreflightOptions: {
        allowOrigins: apigateway.Cors.ALL_ORIGINS,
        allowMethods: apigateway.Cors.ALL_METHODS,
      },
    });

    const oracleResource = api.root.addResource("oracle");
    oracleResource.addMethod(
      "POST",
      new apigateway.LambdaIntegration(oracleFunction)
    );

    // Outputs
    new cdk.CfnOutput(this, "ApiUrl", {
      value: api.url,
      description: "Cufflink Oracle API endpoint",
    });

    new cdk.CfnOutput(this, "CatalogBucketName", {
      value: catalogBucket.bucketName,
      description: "S3 bucket for cufflink catalog images",
    });
  }
}
