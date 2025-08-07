# GitHub Repository Setup Guide

## Creating a GitHub Repository

1. **Sign in to GitHub**
   - Go to [GitHub](https://github.com) and sign in to your account

2. **Create a New Repository**
   - Click on the '+' icon in the top-right corner
   - Select 'New repository'
   - Enter a repository name (e.g., 'domain-ai-system')
   - Add a description (optional)
   - Choose visibility (Public or Private)
   - Do NOT initialize with README, .gitignore, or license as we already have these files
   - Click 'Create repository'

3. **Push Your Local Repository to GitHub**
   - After creating the repository, GitHub will show commands to push an existing repository
   - Run the following commands in your terminal:

   ```bash
   # Add the remote repository URL
   git remote add origin https://github.com/yourusername/domain-ai-system.git

   # Push your local repository to GitHub
   git push -u origin master
   ```

## Setting Up GitHub Actions (Optional)

If you want to set up continuous integration/continuous deployment (CI/CD) with GitHub Actions:

1. **Create a GitHub Actions Workflow File**
   - Create a directory `.github/workflows` in your project root
   - Create a file named `ci.yml` in this directory

2. **Add the Following Content to `ci.yml`**

   ```yaml
   name: CI/CD Pipeline

   on:
     push:
       branches: [ master ]
     pull_request:
       branches: [ master ]

   jobs:
     frontend-build:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v3
         - name: Set up Node.js
           uses: actions/setup-node@v3
           with:
             node-version: '18'
             cache: 'npm'
             cache-dependency-path: frontend/package-lock.json
         - name: Install dependencies
           working-directory: ./frontend
           run: npm ci
         - name: Build
           working-directory: ./frontend
           run: npm run build
         - name: Lint
           working-directory: ./frontend
           run: npm run lint

     backend-build:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v3
         - name: Set up Python
           uses: actions/setup-python@v4
           with:
             python-version: '3.11'
             cache: 'pip'
         - name: Install dependencies
           working-directory: ./backend
           run: |
             python -m pip install --upgrade pip
             pip install -r requirements.txt
         - name: Lint
           working-directory: ./backend
           run: |
             pip install black
             black --check .

     ai-services-build:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v3
         - name: Set up Python
           uses: actions/setup-python@v4
           with:
             python-version: '3.11'
             cache: 'pip'
         - name: Install dependencies
           working-directory: ./ai-services
           run: |
             python -m pip install --upgrade pip
             pip install -r requirements.txt
         - name: Lint
           working-directory: ./ai-services
           run: |
             pip install black
             black --check .
   ```

3. **Commit and Push the Workflow File**

   ```bash
   git add .github/workflows/ci.yml
   git commit -m "Add GitHub Actions workflow"
   git push
   ```

## Protecting Your Main Branch (Optional)

1. **Go to Repository Settings**
   - Navigate to your repository on GitHub
   - Click on 'Settings'
   - Select 'Branches' from the left sidebar

2. **Add Branch Protection Rule**
   - Click on 'Add rule'
   - In 'Branch name pattern', enter 'master'
   - Check 'Require pull request reviews before merging'
   - Check 'Require status checks to pass before merging'
   - Select the status checks you want to require (e.g., the CI jobs you set up)
   - Click 'Create'

## Collaborating with Others

1. **Adding Collaborators**
   - Go to repository 'Settings'
   - Select 'Collaborators' from the left sidebar
   - Click 'Add people'
   - Enter GitHub usernames or email addresses
   - Select the appropriate role

2. **Working with Issues**
   - Use GitHub Issues to track tasks, enhancements, and bugs
   - Create descriptive issue titles and detailed descriptions
   - Use labels to categorize issues

3. **Pull Request Workflow**
   - Create a new branch for each feature or bug fix
   - Make changes in your branch
   - Create a pull request to merge your changes into the main branch
   - Request reviews from collaborators
   - Address review comments
   - Merge the pull request when approved

## Additional Resources

- [GitHub Documentation](https://docs.github.com)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [GitHub Flow Guide](https://guides.github.com/introduction/flow/)