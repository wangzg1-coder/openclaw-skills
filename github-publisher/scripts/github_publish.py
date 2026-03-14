#!/usr/bin/env python3
import os
import sys
import json
import subprocess
import argparse
import requests

def run_command(command, cwd=None):
    result = subprocess.run(command, shell=True, cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error executing command: {command}")
        print(f"Stdout: {result.stdout}")
        print(f"Stderr: {result.stderr}")
        return False, result.stderr
    return True, result.stdout

def create_github_repo(username, token, repo_name, description, private):
    url = "https://api.github.com/user/repos"
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }
    data = {
        "name": repo_name,
        "description": description,
        "private": private
    }
    response = requests.post(url, headers=headers, json=data)
    if response.status_code == 201:
        return True, response.json()["clone_url"]
    else:
        return False, response.text

def main():
    parser = argparse.ArgumentParser(description="Publish a local directory to a new GitHub repository.")
    parser.add_argument("--username", required=True, help="GitHub username")
    parser.add_argument("--token", required=True, help="GitHub Personal Access Token")
    parser.add_argument("--repo-name", required=True, help="Name of the new repository")
    parser.add_argument("--dir", required=True, help="Local directory to publish")
    parser.add_argument("--description", default="Published via OpenClaw", help="Repository description")
    parser.add_argument("--private", action="store_true", help="Make the repository private")
    parser.add_argument("--user-email", help="Git user email for commits")

    args = parser.parse_args()

    abs_dir = os.path.abspath(args.dir)
    if not os.path.isdir(abs_dir):
        print(f"Error: {abs_dir} is not a directory")
        sys.exit(1)

    # 1. Create Repo on GitHub
    print(f"Creating repository '{args.repo_name}' on GitHub...")
    success, result = create_github_repo(args.username, args.token, args.repo_name, args.description, args.private)
    if not success:
        # Check if repo already exists
        if "name already exists" in result:
            print("Repository already exists. Attempting to push to existing repo.")
            clone_url = f"https://github.com/{args.username}/{args.repo_name}.git"
        else:
            print(f"Failed to create repository: {result}")
            sys.exit(1)
    else:
        clone_url = result

    # 2. Initialize and Push
    print("Initializing git and pushing files...")
    
    # Configure remote with token for authentication
    auth_clone_url = clone_url.replace("https://", f"https://{args.username}:{args.token}@")

    commands = [
        "git init",
        f"git config user.name \"{args.username}\"",
        f"git config user.email \"{args.user_email if args.user_email else args.username + '@users.noreply.github.com'}\"",
        "git add .",
        "git commit -m \"Initial commit from OpenClaw\"",
        "git branch -M main",
        f"git remote add origin {auth_clone_url}",
        "git push -u origin main"
    ]

    for cmd in commands:
        success, output = run_command(cmd, cwd=abs_dir)
        if not success:
            if "remote origin already exists" in output:
                 run_command("git remote set-url origin " + auth_clone_url, cwd=abs_dir)
                 run_command("git push -u origin main", cwd=abs_dir)
                 break
            print(f"Operation failed at: {cmd}")
            sys.exit(1)

    print(f"Successfully published to {clone_url}")

if __name__ == "__main__":
    main()
