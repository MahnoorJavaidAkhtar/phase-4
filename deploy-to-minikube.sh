#!/bin/bash
set -e

echo "=== Todo App Deployment to Minikube ==="
echo ""

# Check if Docker is running
echo "Checking Docker status..."
if ! docker ps > /dev/null 2>&1; then
    echo "ERROR: Docker is not running. Please start Docker Desktop and try again."
    exit 1
fi

# Check if minikube is running
echo "Checking minikube status..."
if ! minikube status > /dev/null 2>&1; then
    echo "Starting minikube..."
    minikube start --driver=docker
else
    echo "Minikube is already running"
fi

# Build Docker images
echo ""
echo "Building Docker images..."
echo "Building backend image..."
docker build -t todo-backend:v1.0.0 ./backend

echo "Building frontend image..."
docker build -t todo-frontend:v1.0.0 ./frontend

# Load images into minikube
echo ""
echo "Loading images into minikube..."
minikube image load todo-backend:v1.0.0
minikube image load todo-frontend:v1.0.0

# Verify images are loaded
echo ""
echo "Verifying images in minikube..."
minikube image ls | grep todo

# Create secrets if they don't exist
echo ""
echo "Setting up secrets..."
if [ ! -f k8s/overlays/dev/secrets.yaml ]; then
    echo "Creating secrets.yaml from example..."
    cp k8s/overlays/dev/secrets.yaml.example k8s/overlays/dev/secrets.yaml
    echo "WARNING: Using example secrets. Please update k8s/overlays/dev/secrets.yaml with real values."
fi

# Deploy using kustomize
echo ""
echo "Deploying application to minikube..."
kubectl apply -k k8s/overlays/dev

# Wait for deployments to be ready
echo ""
echo "Waiting for deployments to be ready..."
kubectl wait --for=condition=available --timeout=300s deployment/backend -n todo-app
kubectl wait --for=condition=available --timeout=300s deployment/frontend -n todo-app

# Get service URLs
echo ""
echo "=== Deployment Complete ==="
echo ""
echo "Getting service URLs..."
echo ""
echo "Backend API:"
minikube service backend -n todo-app --url
echo ""
echo "Frontend:"
minikube service frontend -n todo-app --url
echo ""
echo "To access the services, run:"
echo "  minikube service frontend -n todo-app"
echo "  minikube service backend -n todo-app"
echo ""
echo "To view pods:"
echo "  kubectl get pods -n todo-app"
echo ""
echo "To view logs:"
echo "  kubectl logs -f deployment/backend -n todo-app"
echo "  kubectl logs -f deployment/frontend -n todo-app"
