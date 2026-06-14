import os
import subprocess
from datetime import datetime, timedelta

DEMO_DIR = "melty_demo_repo"

def run_cmd(cmd):
    subprocess.run(cmd, shell=True, cwd=DEMO_DIR, check=True, capture_output=True)

def create_commit(message, lines, minutes_ago):
    # Create a fake file modification
    filename = "app.py"
    filepath = os.path.join(DEMO_DIR, filename)
    
    with open(filepath, "a") as f:
        for i in range(lines):
            f.write(f"# Fake line of code {i} for {message}\n")
    
    # Calculate past timestamp
    commit_time = datetime.now() - timedelta(minutes=minutes_ago)
    date_str = commit_time.strftime('%a %b %d %H:%M:%S %Y %z')
    
    # Stage and commit with specific timestamp
    run_cmd("git add .")
    
    # We use environment variables to fake the git commit time
    env = os.environ.copy()
    env["GIT_AUTHOR_DATE"] = date_str
    env["GIT_COMMITTER_DATE"] = date_str
    
    subprocess.run(
        f'git commit -m "{message}"', 
        shell=True, 
        cwd=DEMO_DIR, 
        env=env,
        capture_output=True
    )

def setup_demo():
    if not os.path.exists(DEMO_DIR):
        os.makedirs(DEMO_DIR)
    
    # Initialize repo
    run_cmd("git init")
    
    print("Generating standard human commits (~15 lines per commit)...")
    create_commit("Initial commit", 20, 120)
    create_commit("Setup basic routing", 15, 100)
    create_commit("Fix typo in header", 5, 90)
    create_commit("Add error handling", 18, 60)
    
    print("Generating AI-assisted commits (massive dumps in short time)...")
    # 200 lines added just 2 minutes after the last commit -> Triggers AI heuristic!
    create_commit("Generate complex authentication flow via Melty", 250, 58) 
    
    create_commit("Human tweak to auth", 12, 40)
    
    # Another massive AI dump
    create_commit("Scaffold complete dashboard grid via Melty", 310, 15)
    
    create_commit("Final polish", 8, 2)
    
    print(f"\n✅ Demo repo created at ./{DEMO_DIR}")
    print("Copy this absolute path and paste it into the React Dashboard to test.")

if __name__ == "__main__":
    setup_demo()