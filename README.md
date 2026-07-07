# Nexus OCR Hub API

Nexus OCR Hub API is a robust, high-performance Optical Character Recognition (OCR) gateway built on top of **FastAPI** and **PaddleOCR**. It provides a fast image-to-text conversion endpoint, securely managed through a built-in Dark-themed Admin Dashboard.

## 🚀 Features

- **Blazing Fast OCR Engine:** Powered by PaddleOCR running globally for instant inference.
- **Dynamic Data Formatting:** Supports "Raw Text" extraction as well as customized formats (e.g., extracting "SG Home Number" like `#12-345`).
- **Secure API Management:** Create, list, and revoke API Keys via an intuitive Dashboard. Keys are securely stored using bcrypt hashing and prefix lookups.
- **Admin Control Center:** Multi-user admin support with encrypted credentials and password recovery endpoints.
- **Direct Testing UI:** Test your API Keys and OCR Engine directly from the Dashboard by uploading an image.

---

## 🛠️ Local Installation & Setup

Follow these steps to run the OCR API locally on your machine without Docker.

### 1. Prerequisites
- **Python 3.10** (Make sure Python is installed and accessible in your terminal).

### 2. Setup Virtual Environment
Open your terminal inside the project directory and create a virtual environment:
```bash
python -m venv venv
```

### 3. Install Dependencies
Activate the virtual environment and install the required packages:

**For Windows (CMD/PowerShell):**
```cmd
.\venv\Scripts\activate
pip install -r requirements.txt
```

**For Git Bash / Linux:**
```bash
source venv/Scripts/activate
pip install -r requirements.txt
```

---

## 🖥️ How to Run Locally

We have provided quick execution scripts to start the server instantly.

**Using Windows (CMD/PowerShell):**
```cmd
.\run.bat
```

**Using Git Bash / Linux:**
```bash
./run.sh
```

The FastAPI server will boot up using Uvicorn. Once it says `Application startup complete`, the API is ready!

---

## 🔑 Accessing the Dashboard

Open your web browser and navigate to:
**👉 http://localhost:8000/dashboard**

### Default Credentials
Upon the very first execution, the system will auto-generate an initial database (`data/app.db`) with a default administrator account.

- **Username:** `admin`
- **Password:** `admin`

> **Note:** For security purposes, please login to the dashboard, create a new Admin account for yourself, and delete the default `admin` user!

---

## 📡 API Integration Usage

Once you generate an **API Key** from the Dashboard, you can make HTTP `POST` requests from any of your external projects (e.g., NestJS, Express).

**Endpoint:** `POST http://localhost:8000/api/v1/ocr`

**Headers:**
- `X-API-Key: sk_... (Your Generated Key)`

**Body (Form-Data):**
- Key: `files` | Type: `File` | Value: *(Your Image File)*
*(You can upload multiple files at once by passing multiple `files` keys)*

Enjoy building with Nexus OCR! 🚀
