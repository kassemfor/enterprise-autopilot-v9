# Enterprise Autopilot V9

> 🚀 AI-powered enterprise document generation platform with multi-tenant project management, role-based access control, and automated publishing workflows.

![Version](https://img.shields.io/badge/version-9.0-purple)
![License](https://img.shields.io/badge/license-MIT-blue)
![Python](https://img.shields.io/badge/python-3.9+-green)
![React](https://img.shields.io/badge/react-18+-cyan)

## ✨ Features

### 🏢 Multi-Tenant Architecture
- **Organizations & Projects**: Create isolated workspaces for different teams
- **Role-Based Access Control**: Admin, Author, Reviewer, and Viewer roles
- **Project Membership**: Granular user permissions per project

### 📄 Template Management
- Upload custom document templates (Markdown, DOCX, etc.)
- Define required sections and diagrams per template type
- Create **Template Packs** for bundled document generation

### 📋 Rubrics & Policies
- **Rubrics**: Quality criteria and guidelines for document generation
- **Policies**: Publishing gates with automated compliance checking
- YAML-based configuration for easy customization

### ⚡ AI-Powered Generation
- Goal-driven document generation
- Support for supplementary documents
- Structured output following templates and rubrics

### 🔐 Security
- **Encrypted at-rest storage** (Fernet encryption)
- JWT-based authentication
- Project-scoped data isolation

### 🎨 Modern UI
- Dark theme with glassmorphism effects
- Animated toast notifications
- Responsive design for all devices

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- npm or yarn

### Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

---

## 📖 User Guide

### User Management & Credentials

**Security Warning**: This application does not include default credentials. User credentials must be configured securely during deployment via:

- **Environment-based configuration** for initial user setup
- **Secure credential storage** (not in code or documentation)
- **Role-based access control** (Admin, Author, Reviewer, Viewer)
- **JWT-based authentication** for API access

**For development/testing**: Configure users through the application's admin interface after deployment.


### Getting Started Workflow

1. **Login**: Use your configured credentials (set during deployment)
2. **Create Organization**: Enter org name → Click "Create Org"
3. **Create Project**: Select org, enter project name → Click "Create Project"
4. **Set Membership**: Add users to the project with appropriate roles
5. **Bootstrap Project**: Click "🚀 Bootstrap Project" to auto-populate templates, rubrics, and policies
6. **Generate Documents**: Enter your goal, select templates → Click "⚡ Generate"

### Admin Wizard

The Admin Wizard (visible to admin users) provides:
- Organization management
- Project creation
- User membership assignment  
- One-click project bootstrapping

### Project Workspace

Select a project to:
- View/upload templates
- Configure rubrics for quality criteria
- Set publishing policies
- Create template packs for bundled generation

### Document Generation

1. Enter your **Generation Goal** (e.g., "Create HLD for payment microservice")
2. Select **Templates** to generate or choose a **Template Pack**
3. Optionally attach **Supporting Documents**
4. Click **⚡ Generate**
5. Download the generated bundle or **Publish** through policy gates

---

## 🛠️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATA_ENCRYPTION_KEY` | Fernet key for encrypted storage | (plaintext fallback) |
| `JWT_SECRET_KEY` | Secret for JWT tokens | `change_me_in_production` |
| `VITE_API_BASE` | Frontend API URL | Auto-detected |

### Generate Encryption Key

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

### Project Data Structure

```
backend/data/projects/<project_id>/
├── templates/          # Template files
├── rubrics/            # Rubric files  
├── policies/           # Policy files
├── templates.enc       # Encrypted template metadata
├── rubrics.enc         # Encrypted rubric metadata
├── policies.enc        # Encrypted policy metadata
└── template_packs.enc  # Encrypted pack definitions
```

---

## 🔌 API Reference

### Authentication

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/auth/login` | POST | Login with username/password |
| `/auth/me` | GET | Get current user info |

### Organizations & Projects

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/orgs` | GET | List organizations |
| `/orgs/create` | POST | Create organization |
| `/projects` | GET | List projects |
| `/projects/create` | POST | Create project |
| `/projects/membership` | POST | Set user project membership |
| `/projects/{id}/bootstrap` | POST | Bootstrap with sample data |

### Templates & Assets

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/templates` | GET | List templates |
| `/templates/upload` | POST | Upload template |
| `/template-packs` | GET | List template packs |
| `/template-packs/create` | POST | Create template pack |
| `/rubrics` | GET | List rubrics |
| `/rubrics/upload` | POST | Upload rubric |
| `/policies` | GET | List policies |
| `/policies/upload` | POST | Upload policy |

### Generation

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/generate` | POST | Generate documents |
| `/runs/{id}/publish` | POST | Publish with policy check |

---

## 🐳 Docker

```bash
docker-compose up --build
```

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## 📜 License

MIT License - see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- Built with FastAPI, React, and Vite
- UI design inspired by modern glassmorphism principles
- Icons and fonts from Google Fonts (Inter, JetBrains Mono)
