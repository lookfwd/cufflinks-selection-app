#!/usr/bin/env node
import "source-map-support/register";
import * as cdk from "aws-cdk-lib";
import { CufflinkOracleStack } from "../lib/cufflink-oracle-stack";

const app = new cdk.App();

new CufflinkOracleStack(app, "CufflinkOracleStack", {
  env: {
    account: process.env.CDK_DEFAULT_ACCOUNT,
    region: process.env.CDK_DEFAULT_REGION,
  },
});
