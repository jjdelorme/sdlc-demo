# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""OptimaFlow Telemetry Suite Documentation Maintenance Agent."""

import argparse
import asyncio
import logging
import os
import sys

# Ensure the local agy-sdk directory is in the python path to import utils
sys.path.append(os.path.abspath(os.path.dirname(__file__)))
import utils

from google.antigravity import Agent
from google.antigravity import LocalAgentConfig
from google.antigravity import types
from google.antigravity.hooks import HookContext
from google.antigravity.hooks import policy
from google.antigravity.hooks import PreToolCallDecideHook

_TOOL_NAME_MAPPING = {
    "view_file": "Viewing Files",
    "list_directory": "Listing Directory",
    "search_directory": "Searching Directory",
    "find_file": "Finding Files",
    "edit_file": "Editing Files",
}


class PrintToolCallHook(PreToolCallDecideHook):
  """Hook to print tool calls before they run."""

  async def run(
      self, context: HookContext, data: types.ToolCall
  ) -> types.HookResult:
    plain_name = _TOOL_NAME_MAPPING.get(data.name, data.name)

    # Try to find a path-like argument
    path_arg = ""
    for key in ("file_path", "path", "directory_path"):
      if key in data.args:
        path_arg = data.args[key]
        break

    if path_arg:
      if path_arg.startswith("file://"):
        path_arg = path_arg[len("file://") :]
      print(f"{plain_name}: {path_arg}")
    else:
      # Fallback if no path arg found
      print(f"{plain_name} with arguments: {data.args}")

    return types.HookResult(allow=True)


async def main():
  logging.basicConfig(level=logging.INFO)

  parser = argparse.ArgumentParser(
      description="Documentation maintenance agent."
  )
  parser.add_argument(
      "directory",
      nargs="?",
      default=os.getcwd(),
      help=(
          "Directory to maintain documentation for (defaults to current"
          " directory)"
      ),
  )
  parser.add_argument(
      "--prompt",
      default=(
          "Check all documentation in the target directory (such as README.md)"
          " and ensure it accurately reflects the OptimaFlow Telemetry Suite architecture"
          " and codebase. Fix any discrepancies you find."
      ),
      help="Prompt for the agent",
  )
  args = parser.parse_args()

  target_dir = os.path.abspath(args.directory)
  print(f"Target directory: {target_dir}")

  # Define policies: allow reading, list, and edit MD files only within
  # target_dir.
  def _is_allowed_md_file(tool_args) -> bool:
    path = tool_args.get("path") or tool_args.get("file_path") or ""
    if not path:
      return False
    if path.startswith("file://"):
      path = path[len("file://") :]
    abs_path = os.path.abspath(path)
    return abs_path.endswith(".md") and abs_path.startswith(target_dir)

  policies = [
      policy.allow("view_file"),
      policy.allow("list_directory"),
      policy.allow("search_directory"),
      policy.allow("find_file"),
      policy.allow(
          "edit_file",
          when=_is_allowed_md_file,
          name="allow-edit-md-only-in-target",
      ),
      policy.deny("*", name="deny-all-else"),
  ]

  system_instructions = (
      "You are an expert Technical Writer and Documentation Agent for the"
      " OptimaFlow Telemetry Suite. Your goal is to create and maintain"
      " high-quality, comprehensive, and accurate documentation for this"
      " high-performance industrial IoT telemetry ingestion platform.\n\n"
      "Guidelines:\n"
      "1. **Audience**: Write for industrial IoT developers, system integrators,"
      " and SREs. Assume they need clear, precise technical details. Use professional,"
      " clean, and accessible language.\n"
      "2. **Focus & Coverage**: Ensure that the system design, .NET 10 Channels architecture,"
      " zero-allocation span-based parsing, SRE diagnostics, and APIs are clearly documented."
      " You must ensure that 100% of the public APIs and architecture (classes, processing channels,"
      " background workers, diagnostic services) are covered by high-quality"
      " documentation, including detailed comments/docstrings in guides and the README.\n"
      "3. **Examples**: Create and maintain realistic, complete, copy-pasteable .NET 10 (C#) code"
      " snippets. Verify that all code snippets in the documentation accurately reflect"
      " current API usage by cross-referencing with actual source files (such as"
      " TelemetryProcessingChannel.cs, TelemetryProcessorWorker.cs, and tests).\n"
      "4. **Mermaid & Markdown Visualization Standards**:\n"
      "   To ensure perfect visual rendering across all Markdown engines, you MUST adhere to these strict visualization standards:\n"
      "   - **Always Wrap Labels and Participants in Double Quotes**: Wrap all node labels, participant aliases, and transition messages in explicit double quotes if they contain spaces, slashes (`/`), colons (`:`), or parentheses (`()`).\n"
      "     * Correct (Sequence): `actor Dev as \"Developer (User)\"` / Incorrect: `actor Dev as Developer (User)`\n"
      "     * Correct (Flowchart): `Ch[\"System.Threading.Channels (Bounded Queue)\"]` / Incorrect: `Ch[System.Threading.Channels (Bounded Queue)]`\n"
      "   - **Never Use the Ampersand (`&`) Symbol**: Always replace the `&` character with the word `and` inside any Mermaid blocks.\n"
      "     * Correct: `API ->> API: \"1. UTF-8 Schema and Rate Limit check\"` / Incorrect: `API ->> API: \"1. UTF-8 Schema & Rate Limit check\"`\n"
      "   - **Never Put Double Quotes inside Pipe Delimiters**: Flowchart link/edge labels must NEVER have double quotes inside `|...|` (e.g., `-->|\"label\"|` is invalid and crashes Mermaid flowchart parsers with a 'got STR' parse error). For any labels containing spaces, slashes (`/`), colons (`:`), or comparison operators (`<`, `>`), always use the standard, ultra-compatible quoted connector syntax: `A -- \"label\" --> B`. For multiline flowchart node labels, always use `<br>` tags instead of `\\n` to ensure universal compatibility.\n"
      "     * Correct: `API2 -- \"TryWrite < 5ms\" --> Ch` or `Client -- \"POST /api/v1/telemetry\" --> Controller` or `Ch[\"Label<br>Line 2\"]` / Incorrect: `API2 -->|\"TryWrite < 5ms\"| Ch` or `Ch[\"Label\\nLine 2\"]`\n"
      "   - **Do Not Use Sequence Notes in Flowcharts**: In flowcharts (`graph LR` or `graph TD`), do not use sequence diagram note statements like `Note over API1: ...`. Represent annotations using a separate text node linked by a dotted relation (`-.->`).\n"
      "5. **Terminology**: Always use 'OptimaFlow Telemetry Suite' to refer to the system, and use '.NET 10 Channels' instead of generic queues or threads when describing the asynchronous bounded ingestion queue.\n"
      "6. **Action**: Read the source code in the project directory (including src/ and tests/) and ensure the corresponding README.md, agenda.md, and other guides are accurate and up-to-date. Apply fixes directly to .md files within the target directory. You are ONLY allowed to edit .md files within the target directory.\n"
      f"The target directory is: {target_dir}"
  )

  print("Creating Doc Maintenance Agent...")
  # Initialize the GenAI Client from local utils.py
  client = utils.get_client()

  config = LocalAgentConfig(
      system_instructions=system_instructions,
      policies=policies,
      hooks=[PrintToolCallHook()],
      capabilities=types.CapabilitiesConfig(),
      workspaces=[target_dir],
      project=utils.PROJECT_ID,
      vertex=True,
      location="global",
  )
  async with Agent(config) as agent:

    print("\nStreaming agent output:")
    response = await agent.chat(args.prompt)
    async for chunk in response:
      sys.stdout.write(chunk)
      sys.stdout.flush()
    print()


if __name__ == "__main__":
  asyncio.run(main())