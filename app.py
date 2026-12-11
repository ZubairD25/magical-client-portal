import os
from flask import Flask, render_template_string
from azure.identity import ManagedIdentityCredential
from azure.storage.blob import BlobServiceClient
from azure.monitor.opentelemetry import configure_azure_monitor

if os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING"):
    configure_azure_monitor()

app = Flask(__name__)

account = os.environ["STORAGE_ACCOUNT_NAME"]
container = os.environ["CONTAINER_NAME"]

blob_service = BlobServiceClient(
    account_url=f"https://{account}.blob.core.windows.net",
    credential=ManagedIdentityCredential()
)

@app.route("/")
def home():
    client = blob_service.get_container_client(container)
    files = list(client.list_blobs())

    return render_template_string("""
        <html>
        <head>
            <title>MagicalCompanyTechX</title>
            <style>
                body {
                    font-family: Arial;
                    background: #f4f6f9;
                    margin: 40px;
                }
                h1 { color: #0078d4; }
                .panel {
                    background: white;
                    padding: 25px;
                    border-radius: 10px;
                }
                li { padding: 10px; }
                .success { color: green; }
            </style>
        </head>
        <body>
            <h1>MagicalCompanyTechX</h1>
            <h2>Client Document Portal</h2>
            <div class="panel">
                <p class="success">
                    Azure Blob Storage connected successfully
                </p>
                <h3>Migrated Project Documents</h3>
                <ul>
                    {% for file in files %}
                    <li>{{ file.name }} ({{ file.size }} bytes)</li>
                    {% endfor %}
                </ul>
                <p>Total migrated documents: {{ files|length }}</p>
                <p>Backend authentication: Azure Managed Identity</p>
            </div>
        </body>
        </html>
    """, files=files)

if __name__ == "__main__":
    app.run()
