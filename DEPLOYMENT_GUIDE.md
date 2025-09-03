# ZOE AI Life Coach - InfinityFree Deployment Guide

## 🚀 Automated CI/CD Pipeline Setup

This repository includes a complete CI/CD pipeline that automatically deploys your ZOE AI Life Coach bot to InfinityFree hosting.

### 📋 Prerequisites

1. **InfinityFree Account**: Sign up at [InfinityFree](https://infinityfree.net/)
2. **GitHub Repository**: Fork or upload this code to your GitHub account
3. **Telegram Bot Token**: Get from [@BotFather](https://t.me/botfather)
4. **API Keys**: OpenAI, Anthropic, and Groq API keys

### 🔧 Setup Instructions

#### 1. GitHub Repository Setup

1. **Fork/Upload** this repository to your GitHub account at `https://github.com/Rajanm001`
2. **Go to Repository Settings** → **Secrets and variables** → **Actions**
3. **Add the following secrets**:

```
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here  
GROQ_API_KEY=your_groq_api_key_here
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
SECRET_KEY=your_secret_key_here
JWT_SECRET_KEY=your_jwt_secret_key_here

FTP_SERVER=your_infinityfree_ftp_server
FTP_USERNAME=your_infinityfree_ftp_username  
FTP_PASSWORD=your_infinityfree_ftp_password
```

#### 2. InfinityFree Setup

1. **Sign up** at InfinityFree and create a new website
2. **Get FTP credentials** from your InfinityFree control panel
3. **Note down**:
   - FTP Server (usually something like `ftpupload.net`)
   - FTP Username (usually `epiz_xxxxxxxx`)
   - FTP Password

#### 3. Configure GitHub Secrets

Add these secrets in your GitHub repository:

| Secret Name | Description | Example |
|-------------|-------------|---------|
| `OPENAI_API_KEY` | Your OpenAI API key | `sk-proj-...` |
| `ANTHROPIC_API_KEY` | Your Anthropic API key | `sk-ant-...` |
| `GROQ_API_KEY` | Your Groq API key | `gsk_...` |
| `TELEGRAM_BOT_TOKEN` | Your Telegram bot token | `1234567890:ABC...` |
| `SECRET_KEY` | Random secret key | `your_secret_key_here` |
| `JWT_SECRET_KEY` | JWT secret key | `your_jwt_secret_key_here` |
| `FTP_SERVER` | InfinityFree FTP server | `ftpupload.net` |
| `FTP_USERNAME` | InfinityFree FTP username | `epiz_12345678` |
| `FTP_PASSWORD` | InfinityFree FTP password | `your_ftp_password` |

### 🔄 How the CI/CD Pipeline Works

#### Trigger Events
- **Push to main/master branch** → Automatic deployment
- **Pull requests** → Testing only (no deployment)

#### Pipeline Stages

1. **🧪 Testing Stage**
   - Sets up Python 3.11 environment
   - Installs dependencies
   - Runs tests (if available)
   - Performs code linting

2. **📦 Build Stage**
   - Creates deployment package
   - Generates production environment file
   - Creates web interface files
   - Prepares bot startup scripts

3. **🚀 Deploy Stage**
   - Uploads files to InfinityFree via FTP
   - Sets up web interface
   - Configures bot startup

4. **📢 Notification Stage**
   - Reports deployment status
   - Provides success/failure feedback

### 📁 Deployment Structure

```
InfinityFree htdocs/
├── index.php              # Web interface
├── .htaccess              # Server configuration
├── .env                   # Environment variables
├── start.py               # Bot startup script
├── requirements.txt       # Python dependencies
├── life_coach/           # Bot application
└── frontend/             # Frontend files
```

### 🌐 Accessing Your Bot

After deployment:

1. **Web Interface**: `https://yourdomain.infinityfree.net`
2. **Telegram Bot**: `https://t.me/your_bot_username`
3. **Bot Status**: Check the web interface for bot status

### 🔧 Manual Deployment (Alternative)

If you prefer manual deployment:

1. **Download** the repository
2. **Upload** files to InfinityFree htdocs folder
3. **Configure** environment variables
4. **Start** the bot using the control panel

### 🐛 Troubleshooting

#### Common Issues

1. **FTP Connection Failed**
   - Check FTP credentials in GitHub secrets
   - Verify InfinityFree account is active

2. **Bot Not Starting**
   - Verify Telegram bot token
   - Check API keys are correct
   - Review error logs in InfinityFree control panel

3. **Dependencies Issues**
   - InfinityFree supports Python 3.x
   - All dependencies are listed in requirements.txt

#### Debugging Steps

1. **Check GitHub Actions logs** for deployment errors
2. **Verify InfinityFree control panel** for file uploads
3. **Test API keys** individually
4. **Check bot token** with @BotFather

### 📊 Monitoring

- **GitHub Actions**: Monitor deployment status
- **InfinityFree Control Panel**: Check resource usage
- **Telegram Bot**: Test bot responses
- **Web Interface**: Verify online status

### 🔄 Updates

To update your bot:

1. **Push changes** to main/master branch
2. **GitHub Actions** will automatically deploy
3. **Zero downtime** deployment process

### 🎯 Features

✅ **Automated CI/CD Pipeline**
✅ **Zero-Downtime Deployment**  
✅ **Environment Management**
✅ **Error Handling & Logging**
✅ **Web Interface Included**
✅ **FTP Deployment to InfinityFree**
✅ **Automatic Testing**
✅ **Security Headers**

### 📞 Support

If you need help:

1. Check GitHub Actions logs
2. Review InfinityFree documentation
3. Test individual components
4. Verify all credentials are correct

**Your ZOE AI Life Coach bot will be automatically deployed and ready to help users achieve their goals!** 🌟
