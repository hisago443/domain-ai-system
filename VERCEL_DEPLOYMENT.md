# Vercel Deployment Guide

This guide will help you deploy the frontend of the Domain AI System to Vercel.

## Prerequisites

1. A GitHub account
2. A Vercel account (you can sign up at [vercel.com](https://vercel.com) using your GitHub account)
3. Your backend API deployed and accessible via a public URL

## Steps to Deploy

### 1. Push your code to GitHub

```bash
# If you haven't already set up a GitHub repository
git remote add origin https://github.com/yourusername/domain-ai-system.git
git push -u origin main
```

### 2. Connect Vercel to your GitHub repository

1. Log in to your Vercel account
2. Click on "Add New..."
3. Select "Project"
4. Import your GitHub repository
5. Select the "domain-ai-system" repository

### 3. Configure the project

1. Vercel will automatically detect that this is a Next.js project
2. Set the following configuration:
   - **Framework Preset**: Next.js
   - **Root Directory**: frontend
   - **Build Command**: npm run build
   - **Output Directory**: .next
   - **Install Command**: npm install

### 4. Environment Variables

Add the following environment variables in Vercel:

- **NEXT_PUBLIC_API_URL**: Your backend API URL (e.g., https://your-backend-api.com)
- **NEXT_PUBLIC_AI_SERVICES_URL**: Your AI services URL (e.g., https://your-ai-services.com)

### 5. Deploy

Click on "Deploy" and wait for the deployment to complete.

## Post-Deployment

### Custom Domain (Optional)

1. Go to your project settings in Vercel
2. Navigate to "Domains"
3. Add your custom domain

### Continuous Deployment

Vercel automatically deploys your application when you push changes to your GitHub repository. No additional configuration is needed.

## Troubleshooting

### API Connection Issues

If your frontend cannot connect to your backend API, check the following:

1. Ensure your backend API is accessible from the internet
2. Verify that CORS is properly configured on your backend to allow requests from your Vercel domain
3. Check that the NEXT_PUBLIC_API_URL environment variable is correctly set
4. Make sure your backend API is running and healthy

### Build Failures

If your build fails, check the build logs in Vercel for specific errors. Common issues include:

1. Missing dependencies - Make sure all dependencies are in package.json
2. TypeScript errors - Run `npm run type-check` locally before pushing
3. Environment variable configuration issues - Verify all required env vars are set in Vercel

### Common Fixes

1. **TypeScript Errors**: All TypeScript errors have been fixed in the latest version
2. **Build Issues**: The build should work out of the box with the current configuration
3. **API Routes**: API routes are properly configured to use environment variables

## Additional Resources

- [Vercel Documentation](https://vercel.com/docs)
- [Next.js Deployment Documentation](https://nextjs.org/docs/deployment)
- [Environment Variables in Vercel](https://vercel.com/docs/concepts/projects/environment-variables)

## Quick Fixes Applied

The following issues have been resolved for Vercel deployment:

1. ✅ Fixed TypeScript errors in voice-input.tsx
2. ✅ Fixed TypeScript errors in toaster.tsx
3. ✅ Updated API routes to use environment variables
4. ✅ Simplified Vercel configuration
5. ✅ Ensured proper build configuration
6. ✅ Fixed all type checking issues

Your project should now deploy successfully to Vercel!