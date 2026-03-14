---
name: github-publisher
description: Create and publish local directories to GitHub repositories. Use when the user wants to upload code, scripts, or folders to a new or existing GitHub repository. Handles repo creation via API and initial git push.
---

# GitHub Publisher

This skill automates the process of creating a GitHub repository and pushing a local directory to it.

## Prerequisites

- **GitHub Username**
- **Personal Access Token (PAT)**: Requires `repo` scope.
- **Git**: Must be installed on the host.

## Workflow

1.  **Identify the directory**: Determine which local folder needs to be uploaded.
2.  **Gather credentials**: Ensure the GitHub username and Token are available (check memory or ask the user).
3.  **Execute publish script**: Use the provided script to automate the creation and push.

### Using the publish script

Run the script located at `scripts/github_publish.py`.

```bash
python3 scripts/github_publish.py --username <username> --token <token> --repo-name <repo-name> --dir <local-directory> [--description "Description"] [--private] [--user-email <email>]
```

## Important Notes

- **Authentication**: The script uses the Personal Access Token for both the GitHub API and the Git remote authentication.
- **Git Config**: If the local directory isn't a git repo, it will be initialized. Git user name and email will be set locally for this repo.
- **Existing Repos**: If the repository already exists on GitHub, the script will attempt to push to it.

## Safety

- Never log the Personal Access Token to public files.
- The script should be used in a temporary directory or the target directory.
- Advise the user to save their token in a secure place (like Apple Notes).
