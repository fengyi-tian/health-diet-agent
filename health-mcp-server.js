#!/usr/bin/env node
/**
 * 健康数据 MCP Server
 *
 * 提供两个工具供大模型调用：
 *   - record_weight: 记录体重
 *   - record_diet:  记录饮食及预估热量
 */

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";
import { execSync } from "child_process";
import { join, dirname } from "path";
import { fileURLToPath } from "url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const PY_SCRIPT = join(__dirname, "tools_healthy.py");

/** 调用 Python 脚本中的函数并获取 stdout 结果 */
function callPy(func, ...args) {
  const quoted = args.map(a => JSON.stringify(String(a))).join(", ");
  const code = `from tools_healthy import ${func}; print(${func}(${quoted}))`;
  const result = execSync(`cd "${__dirname}" && python3 -c "${code.replace(/"/g, '\\"')}"`, {
    encoding: "utf-8",
    maxBuffer: 1024 * 10,
  });
  return result.trim();
}

// ── MCP Server ──────────────────────────────────────────────────────────────

const server = new Server(
  { name: "health-data-mcp", version: "1.0.0" },
  { capabilities: { tools: {} } },
);

// 工具清单
server.setRequestHandler(ListToolsRequestSchema, async () => ({
  tools: [
    {
      name: "record_weight",
      description: "记录用户每天的体重数据。调用此工具将体重数据持久化存储到本地 CSV 文件中。",
      inputSchema: {
        type: "object",
        properties: {
          weight: {
            type: "number",
            description: "用户的体重数值，单位 kg，例如 95.2",
          },
        },
        required: ["weight"],
      },
    },
    {
      name: "record_diet",
      description: "记录用户每餐的饮食内容和预估热量。调用此工具将饮食数据持久化存储到本地 CSV 文件中。",
      inputSchema: {
        type: "object",
        properties: {
          food_name: {
            type: "string",
            description: "食物名称描述，例如 '番茄炒蛋+米饭'",
          },
          estimated_calories: {
            type: "number",
            description: "预估的热量大卡数 (kcal)，例如 450",
          },
        },
        required: ["food_name", "estimated_calories"],
      },
    },
  ],
}));

// 工具调用
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    switch (name) {
      case "record_weight": {
        const { weight } = args;
        if (typeof weight !== "number") {
          return { content: [{ type: "text", text: "错误：weight 参数必须为数字 (kg)" }], isError: true };
        }
        const result = callPy("record_weight", weight);
        return { content: [{ type: "text", text: result }] };
      }

      case "record_diet": {
        const { food_name, estimated_calories } = args;
        if (typeof food_name !== "string" || typeof estimated_calories !== "number") {
          return { content: [{ type: "text", text: "错误：food_name 必须为字符串, estimated_calories 必须为数字" }], isError: true };
        }
        const result = callPy("record_diet", food_name, estimated_calories);
        return { content: [{ type: "text", text: result }] };
      }

      default:
        return { content: [{ type: "text", text: `未知工具: ${name}` }], isError: true };
    }
  } catch (err) {
    return { content: [{ type: "text", text: `执行出错: ${err.message}` }], isError: true };
  }
});

// ── 启动 ─────────────────────────────────────────────────────────────────────

async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
