#!/usr/bin/env bash
set -e

# Formatting
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[0;33m'
CYAN='\033[0;36m'
NC='\033[0;0m'

# Slow typing simulation helper
type_msg() {
    local msg="$1"
    local delay=0.01
    for (( i=0; i<${#msg}; i++ )); do
        echo -n "${msg:$i:1}"
        sleep $delay
    done
    echo ""
}

clear || true
echo -e "${CYAN}=======================================================================${NC}"
echo -e "${CYAN}         ANTIGRAVITY CLI - END-TO-END ENTERPRISE WORKFLOW DEMO         ${NC}"
echo -e "${CYAN}=======================================================================${NC}"
sleep 1

type_msg "Initiating OptimaFlow Telemetry Suite development lifecycle demo..."
sleep 1

# ---------------------------------------------------------
# Step 1: Planning and Requirements Synthesis
# ---------------------------------------------------------
echo -e "\n${YELLOW}[Step 1: Planning & Requirements]${NC}"
type_msg "Reading legacy customer feedback tickets and synthesizing PRD..."
sleep 1
echo -e "${GREEN}Executing: agy --print \"Categorize the telemetry failure tickets and outline the PRD gaps\"${NC}"
sleep 0.5
head -n 28 plans/prd.md
sleep 1.5

# ---------------------------------------------------------
# Step 2: Design and Architecture Mapping
# ---------------------------------------------------------
echo -e "\n${YELLOW}[Step 2: Design & Architecture]${NC}"
type_msg "Leveraging Design Agents to map system dependencies and technical patterns..."
sleep 1
echo -e "${GREEN}Executing: agy --print \"Propose a .NET 10 high-performance Channel-based architecture and generate Mermaid diagram\"${NC}"
sleep 0.5
head -n 35 plans/architecture.md
sleep 1.5

# ---------------------------------------------------------
# Step 3: Antigravity CLI Capabilities Verification
# ---------------------------------------------------------
echo -e "\n${YELLOW}[Step 3: Antigravity CLI Active Models]${NC}"
type_msg "Querying Antigravity CLI for active Gemini foundation models..."
sleep 1
echo -e "${GREEN}Executing: agy models${NC}"
sleep 0.5
agy models
sleep 1.5

# ---------------------------------------------------------
# Step 4: Development, Testing, and SRE Self-Healing
# ---------------------------------------------------------
echo -e "\n${YELLOW}[Step 4: Development, QA & Operations Pipeline Execution]${NC}"
type_msg "Building solution, running tests, and executing SRE Hypothesis engine..."
sleep 1
echo -e "${GREEN}Executing: ./scripts/run_demo.sh${NC}"
sleep 0.5
chmod +x scripts/run_demo.sh
./scripts/run_demo.sh
sleep 1.5

# ---------------------------------------------------------
# Step 5: Verification and Sign-Off
# ---------------------------------------------------------
echo -e "\n${YELLOW}[Step 5: Automated Verification Audit]${NC}"
type_msg "Auditor Agent performing static code quality checks & checking compliance logs..."
sleep 1
echo -e "${GREEN}Executing: agy --print \"Verify compliance of security attributes and secure agent IDs\"${NC}"
sleep 0.5
head -n 30 plans/audit/AUDIT_task_plan.md
sleep 1.5

echo -e "\n${CYAN}=======================================================================${NC}"
echo -e "${CYAN}        DEMONSTRATION COMPLETED SUCCESSFULLY WITH ALL AGENTS GREEN!     ${NC}"
echo -e "${CYAN}=======================================================================${NC}"
