#!/bin/bash

echo "🔍 Diagnosing Docker Compose setup..."

echo "1. Checking Docker and Docker Compose versions:"
docker --version
docker-compose --version

echo -e "\n2. Checking if required files exist:"
files_to_check=(
    "docker-compose.yml"
    "Dockerfile.test"
    "requirements.txt"
    "dev_requirements.txt"
    "config/catalog/memory.properties"
    "config/catalog/postgresql.properties"
    "init_db/01_create_test_data.sql"
)

for file in "${files_to_check[@]}"; do
    if [ -f "$file" ]; then
        echo "✅ $file exists"
    else
        echo "❌ $file missing"
    fi
done

echo -e "\n3. Checking directory structure:"
echo "📁 Current directory contents:"
ls -la

echo -e "\n📁 Config directory:"
ls -la config/

echo -e "\n📁 Catalog directory:"
ls -la config/catalog/

echo -e "\n4. Testing Docker Compose validation:"
docker-compose config --quiet && echo "✅ docker-compose.yml is valid" || echo "❌ docker-compose.yml has errors"

echo -e "\n5. Testing simplified compose:"
docker-compose -f docker-compose.debug.yml ps

echo -e "\n🏁 Diagnosis complete!"