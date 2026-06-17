#!/usr/bin/env python3
import os
import shutil
import subprocess

def run_git(args):
    subprocess.run(["git"] + args, check=True)

def main():
    subprocess.run(["dotnet", "build-server", "shutdown"], check=False)
    print("Reconciling and reconstructing Git repository starting point...")
    
    # 1. Delete existing .git directory
    if os.path.exists(".git"):
        shutil.rmtree(".git")
        print("Cleared previous git repository history.")
        
    # 2. Initialize Git
    run_git(["init"])
    run_git(["config", "user.name", "Antigravity Agent"])
    run_git(["config", "user.email", "agent@antigravity.google"])
    print("Initialized new clean Git repository.")

    # 3. Clean up the workspace to the "original state" (only start files)
    # We remove src, tests, plans, and output files, leaving only the start baseline
    for d in ["src", "tests", "plans"]:
        if os.path.exists(d):
            shutil.rmtree(d)
    
    os.makedirs("src", exist_ok=True)
    os.makedirs("plans", exist_ok=True)
    os.makedirs("scripts", exist_ok=True)
    
    # Copy original required start files from backups
    shutil.copy("backup_plans/storyline.md", "plans/storyline.md")
    shutil.copy("backup_plans/raw_tickets.json", "plans/raw_tickets.json")
    shutil.copy("backup_plans/checklist.md", "plans/checklist.md") # Overwrites with unchecked template
    
    backup_dir = "temp_git_backup"
    
    # Copy plans/interactive_player_design.md from backup to be included in 'start' commit
    player_design = os.path.join(backup_dir, "plans/interactive_player_design.md")
    if os.path.exists(player_design):
        shutil.copy(player_design, "plans/interactive_player_design.md")
        print("--> Restored plans/interactive_player_design.md from backup to be included in 'start' commit.")
    elif os.path.exists("backup_plans/interactive_player_design.md"):
        shutil.copy("backup_plans/interactive_player_design.md", "plans/interactive_player_design.md")
        print("--> Restored plans/interactive_player_design.md from backup_plans to be included in 'start' commit.")
    
    # Write Legacy unmodernized telemetry code
    legacy_code = """using System;
using System.Threading;

namespace OptimaFlow.Telemetry.Legacy
{
    /// <summary>
    /// Legacy Telemetry Processor representing the bottlenecked C# 7 synchronous code.
    /// Suffers from heavy synchronization locks, blocking database writes, and high-allocation parsing.
    /// </summary>
    public class LegacyPumpTelemetryProcessor
    {
        private static readonly object _dbLock = new object();
        private readonly string _dbConnection;

        public LegacyPumpTelemetryProcessor(string dbConnection)
        {
            _dbConnection = dbConnection ?? throw new ArgumentNullException(nameof(dbConnection));
        }

        public void ProcessTelemetry(string rawJson)
        {
            // Lock on a single object, causing severe bottlenecking under high sensor frequency (TCK-1092, TCK-1201)
            lock (_dbLock)
            {
                // Synchronous blocking database call under static lock
                Thread.Sleep(50); // Simulates 50ms latency of writing to legacy SQL tables
                
                // Heavy allocations and string splitting instead of zero-allocation span parsing
                string[] parts = rawJson.Split(new[] { ',', '{', '}', '"', ':' }, StringSplitOptions.RemoveEmptyEntries);
                
                Console.WriteLine($"[LEGACY SYNC] Processed telemetry packet: {parts.Length} tokens extracted. DB synchronized lock held.");
            }
        }
    }
}
"""
    with open("src/LegacyPumpTelemetryProcessor.cs", "w") as f:
        f.write(legacy_code)
        
    # Ensure diagnostics and slnx files are gone
    if os.path.exists("OptimaFlowTelemetry.slnx"):
        os.remove("OptimaFlowTelemetry.slnx")
    if os.path.exists("diagnostics_incident.zip"):
        os.remove("diagnostics_incident.zip")
        
    backup_dir = "temp_git_backup"
    
    # Restore demo_walkthrough.cast from backup to be included in the 'start' commit
    cast_backup = os.path.join(backup_dir, "demo_walkthrough.cast")
    if os.path.exists(cast_backup):
        shutil.copy(cast_backup, "demo_walkthrough.cast")
        print("--> Restored demo_walkthrough.cast from backup to be included in 'start' commit.")
    elif os.path.exists("demo_walkthrough.cast"):
        print("--> Keeping existing demo_walkthrough.cast for 'start' commit.")
        
    # Restore the perfect scripts folder from backup to ensure play_demo.py is present in 'start'
    scripts_backup = os.path.join(backup_dir, "scripts")
    if os.path.exists(scripts_backup):
        shutil.copytree(scripts_backup, "scripts", dirs_exist_ok=True)
        print("--> Restored final scripts folder from backup to be included in 'start' commit.")
        
    # Restore the perfect agy-sdk folder from backup to ensure it is present in 'start'
    agy_sdk_backup = os.path.join(backup_dir, "agy-sdk")
    if os.path.exists(agy_sdk_backup):
        shutil.copytree(agy_sdk_backup, "agy-sdk", dirs_exist_ok=True)
        print("--> Restored agy-sdk folder from backup to be included in 'start' commit.")
        
    # Add start files (including the cast recording and player scripts) and commit
    add_files = [".gitignore", "agenda.md", "agents.md", "README.md", "plans/raw_tickets.json", "plans/storyline.md", "plans/checklist.md", "plans/interactive_player_design.md", "src/LegacyPumpTelemetryProcessor.cs", "scripts/", "agy-sdk/"]
    if os.path.exists("demo_walkthrough.cast"):
        add_files.append("demo_walkthrough.cast")
    run_git(["add"] + add_files)
    run_git(["commit", "-m", "Initial state (unmodernized telemetry ingestor)"])
    run_git(["tag", "start"])
    print("--> Committed and tagged 'start'.")
    print("Workspace is now at the pure starting baseline!")

if __name__ == "__main__":
    main()
