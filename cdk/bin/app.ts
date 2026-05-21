#!/usr/bin/env node
import "source-map-support/register";
import * as cdk from "aws-cdk-lib";
import { ClaudeCodeLambdaStack } from "../lib/claude-code-lambda-stack";

const app = new cdk.App();
new ClaudeCodeLambdaStack(app, "ClaudeCodeLambdaStack", {
  env: {
    account: process.env.CDK_DEFAULT_ACCOUNT,
    region: "ap-northeast-1",
  },
});
