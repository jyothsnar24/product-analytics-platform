import os
import time
import subprocess
import sys

def run_docker_cmd(cmd):
    full_cmd = f"docker exec analytics_superset {cmd}"
    print(f"Running: {full_cmd}")
    result = subprocess.run(full_cmd, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"FAILED: {result.stderr}")
        return False
    print("SUCCESS")
    return True

def wait_for_superset():
    print("Waiting for Superset to be responsive...")
    # Simple check loop
    for i in range(30):
        if run_docker_cmd("superset version"):
            return True
        time.sleep(5)
    return False

def setup_superset():
    # 1. Create Admin User
    print("\n--- Creating Admin User ---")
    if not run_docker_cmd("superset fab create-admin --username admin --firstname Admin --lastname User --email admin@example.com --password admin"):
        print("Admin user might already exist or failed.")

    # 2. Upgrade DB
    print("\n--- Upgrading Superset Metastore ---")
    run_docker_cmd("superset db upgrade")

    # 3. Initialize Roles
    print("\n--- Initializing Roles ---")
    run_docker_cmd("superset init")

    # 4. Create Database Connection (via API or CLI?)
    # CLI doesn't easily support adding Databases. 
    # We will use the python API script INSIDE the container or just import datasources.
    # Actually, `superset import_datasources` exists but requires YAML.
    # Let's try to do it via a python script we inject into the container or simpler:
    # Just print instructions for the user because automating the DB connection requires complex API calls 
    # and we can't easily rely on 'requests' inside the container without installing it, 
    # or expose the port to host perfectly.
    
    # Wait, we are on the host. We can verify the port 8088 is open and use requests from HERE.
    # But first, let's ensure the backend is initialized.
    
    print("\nSuperset Initialized (User: admin/admin).")
    print("UI should be available at http://localhost:8088")

if __name__ == "__main__":
    if wait_for_superset():
        setup_superset()
    else:
        print("Superset failed to start.")
        sys.exit(1)
