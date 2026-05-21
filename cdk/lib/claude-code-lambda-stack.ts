import * as cdk from "aws-cdk-lib";
import * as dynamodb from "aws-cdk-lib/aws-dynamodb";
import * as iam from "aws-cdk-lib/aws-iam";
import * as lambda from "aws-cdk-lib/aws-lambda";
import * as s3 from "aws-cdk-lib/aws-s3";
import { Construct } from "constructs";
import * as path from "path";

export class ClaudeCodeLambdaStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props?: cdk.StackProps) {
    super(scope, id, props);

    const outputBucket = new s3.Bucket(this, "OutputBucket", {
      removalPolicy: cdk.RemovalPolicy.DESTROY,
      autoDeleteObjects: true,
      lifecycleRules: [
        {
          expiration: cdk.Duration.days(7),
        },
      ],
    });

    const usageTable = new dynamodb.Table(this, "UsageTable", {
      partitionKey: { name: "userId", type: dynamodb.AttributeType.STRING },
      sortKey: { name: "yearMonth", type: dynamodb.AttributeType.STRING },
      billingMode: dynamodb.BillingMode.PAY_PER_REQUEST,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });

    const lambdaConfig = this.node.tryGetContext("lambda");

    const claudeCodeFunction = new lambda.DockerImageFunction(
      this,
      "ClaudeCodeFunction",
      {
        code: lambda.DockerImageCode.fromImageAsset(
          path.join(__dirname, "../../lambda")
        ),
        architecture: lambda.Architecture.X86_64,
        timeout: cdk.Duration.minutes(15),
        // 東京リージョンのLambdaメモリ上限は3008MB（4096ではない）
        memorySize: 3008,
        ephemeralStorageSize: cdk.Size.mebibytes(3008),
        loggingFormat: lambda.LoggingFormat.JSON,
        environment: {
          CLAUDE_CODE_USE_BEDROCK: "1",
          OUTPUT_BUCKET: outputBucket.bucketName,
          USAGE_TABLE: usageTable.tableName,
          MAX_MONTHLY_COST_USD: lambdaConfig.maxMonthlyCostUsd,
          DEFAULT_MODEL: lambdaConfig.defaultModel,
          DEFAULT_MAX_BUDGET_USD: lambdaConfig.defaultMaxBudgetUsd,
          SUBPROCESS_TIMEOUT_SEC: lambdaConfig.subprocessTimeoutSec,
        },
      }
    );

    outputBucket.grantReadWrite(claudeCodeFunction);
    usageTable.grantReadWriteData(claudeCodeFunction);

    claudeCodeFunction.addToRolePolicy(
      new iam.PolicyStatement({
        actions: [
          "bedrock:InvokeModel",
          "bedrock:InvokeModelWithResponseStream",
        ],
        resources: [
          "arn:aws:bedrock:*::foundation-model/anthropic.*",
          "arn:aws:bedrock:*:*:inference-profile/*anthropic.*",
        ],
      })
    );

    new cdk.CfnOutput(this, "FunctionName", {
      value: claudeCodeFunction.functionName,
    });

    new cdk.CfnOutput(this, "OutputBucketName", {
      value: outputBucket.bucketName,
    });

    new cdk.CfnOutput(this, "UsageTableName", {
      value: usageTable.tableName,
    });
  }
}
