# Enterprise Autopilot V9 - Wiki

## Table of Contents
- [Home](Home.md)
- [Getting Started](Getting-Started.md)
- [User Roles & Permissions](User-Roles.md)
- [Template Management](Template-Management.md)
- [Document Generation](Document-Generation.md)
- [API Reference](API-Reference.md)
- [Troubleshooting](Troubleshooting.md)

---

# Home

Enterprise Autopilot V9 is an AI-powered enterprise document generation platform designed for organizations that need structured, compliant document workflows.

## Key Capabilities

### For Administrators
- Create and manage organizations
- Set up projects with isolated data
- Assign users to projects with specific roles
- Configure encryption for data at rest

### For Authors  
- Upload and manage templates
- Create template packs for bundled generation
- Generate documents using AI
- Attach supporting documentation

### For Reviewers
- Review generated documents
- Publish through policy gates
- Ensure compliance with rubrics

---

# Getting Started

## Step 1: Access the Application

Navigate to [http://localhost:3000](http://localhost:3000)

## Step 2: Login

Use one of the default accounts:
- **Admin**: `admin` / `admin123`
- **Author**: `author` / `author123`
- **Reviewer**: `reviewer` / `reviewer123`

## Step 3: Set Up Your Workspace

1. Create an **Organization** (admin only)
2. Create a **Project** within the organization
3. Add team members via **Set Membership**
4. Click **Bootstrap Project** to initialize with sample templates

## Step 4: Generate Documents

1. Select your project from the dropdown
2. Check the templates you want to generate
3. Enter your generation goal
4. Click **⚡ Generate**
5. Download or publish the results

---

# User Roles & Permissions

| Role | Permissions |
|------|-------------|
| **Admin** | Full access: create orgs, projects, manage users |
| **Project Admin** | Manage project templates, rubrics, policies |
| **Author** | Upload templates, generate documents |
| **Reviewer** | Review and publish documents |
| **Viewer** | Read-only access to project assets |

---

# Template Management

## Uploading Templates

1. Navigate to **Templates & Policies** section
2. Click **Choose File** under Templates
3. Select your template file (Markdown, DOCX, etc.)
4. The template is automatically uploaded and indexed

## Creating Template Packs

Template packs bundle multiple templates for batch generation:

1. Check the templates to include
2. Enter a pack name (e.g., "HLD+LLD+TSA Pack")
3. Click **Create Pack**

## Template Types

- **HLD** - High-Level Design documents
- **LLD** - Low-Level Design documents  
- **TSA** - Technical Solution Architecture
- **GENERIC** - General purpose templates

---

# Document Generation

## Generation Workflow

1. **Select Templates**: Check individual templates or choose a pack
2. **Enter Goal**: Describe what you want to generate
3. **Attach Docs** (optional): Upload supporting documentation
4. **Generate**: Click the generate button
5. **Review**: Check the generated output
6. **Publish**: Apply policy gates and publish

## Policy Gates

Policies enforce rules before publishing:
- Required sections must be present
- Required diagrams must be included
- Custom validation rules

---

# API Reference

## Authentication

```bash
# Login
curl -X POST http://localhost:8001/auth/login \
  -F "username=admin" \
  -F "password=admin123"

# Response: {"access_token": "...", "token_type": "bearer"}
```

## Using Authenticated Endpoints

```bash
curl http://localhost:8001/projects \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Key Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Health check |
| `/auth/login` | POST | Get access token |
| `/auth/me` | GET | Current user info |
| `/orgs` | GET | List organizations |
| `/projects` | GET | List projects |
| `/templates` | GET | List templates |
| `/generate` | POST | Generate documents |

---

# Troubleshooting

## Common Issues

### "Select project first" Warning
**Solution**: Choose a project from the Project Workspace dropdown before performing actions.

### Login Fails
**Possible causes**:
- Wrong credentials
- Backend not running on port 8001
- Check browser console for errors

### Toast Notifications Not Appearing
**Solution**: Ensure the frontend has the latest code (refresh the page).

### Bootstrap Not Creating Templates
**Solution**: Verify you have project_admin role on the selected project.

## Getting Help

1. Check the browser console (F12) for errors
2. Check backend logs in the terminal
3. Verify API endpoint is accessible: `curl http://localhost:8001/health`
