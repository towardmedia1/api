#!/bin/bash

################################################################################
# Production Deployment Script for URL Resolution Engine
# Usage: ./deploy.sh [production|staging]
################################################################################

set -e

ENVIRONMENT=${1:-production}
APP_NAME="url-resolver"
APP_DIR="/opt/$APP_NAME"
SERVICE_NAME="url-resolver.service"
NGINX_CONF="url-resolver.conf"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo_success() { echo -e "${GREEN}✓${NC} $1"; }
echo_error() { echo -e "${RED}✗${NC} $1"; }
echo_info() { echo -e "${YELLOW}ℹ${NC} $1"; }

################################################################################
# Pre-flight checks
################################################################################

echo_info "Starting deployment for environment: $ENVIRONMENT"

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo_error "Please run as root or with sudo"
    exit 1
fi

# Check if required commands exist
for cmd in python3 pip3 systemctl nginx redis-cli; do
    if ! command -v $cmd &> /dev/null; then
        echo_error "Required command not found: $cmd"
        exit 1
    fi
done

echo_success "Pre-flight checks passed"

################################################################################
# Create application user
################################################################################

if ! id -u appuser &> /dev/null; then
    echo_info "Creating application user..."
    useradd -r -m -s /bin/bash appuser
    echo_success "User 'appuser' created"
else
    echo_info "User 'appuser' already exists"
fi

################################################################################
# Setup application directory
################################################################################

echo_info "Setting up application directory..."

mkdir -p $APP_DIR
cd $APP_DIR

# Copy application files
echo_info "Copying application files..."
cp /tmp/url-resolver/main.py $APP_DIR/
cp /tmp/url-resolver/requirements.txt $APP_DIR/

# Create Python virtual environment
echo_info "Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo_info "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo_success "Application files deployed"

################################################################################
# Setup environment configuration
################################################################################

echo_info "Configuring environment..."

if [ ! -f "$APP_DIR/.env" ]; then
    cat > $APP_DIR/.env << 'EOF'
# Production Configuration
REDIS_URL=redis://localhost:6379/0
REDIS_MAX_CONNECTIONS=50
CACHE_TTL_SECONDS=3600
INTERNAL_GATEWAY_URL=https://terabox.com
FIXED_APP_ID=250528
RATE_LIMIT_PER_MINUTE=10
LOG_LEVEL=info
EOF
    echo_success "Environment file created"
else
    echo_info "Environment file already exists, skipping"
fi

# Set proper permissions
chown -R appuser:appuser $APP_DIR
chmod 600 $APP_DIR/.env

echo_success "Environment configured"

################################################################################
# Setup systemd service
################################################################################

echo_info "Installing systemd service..."

cp /tmp/url-resolver/deploy/systemd/$SERVICE_NAME /etc/systemd/system/

# Reload systemd
systemctl daemon-reload

# Enable and start service
systemctl enable $SERVICE_NAME
systemctl restart $SERVICE_NAME

# Wait for service to start
sleep 3

if systemctl is-active --quiet $SERVICE_NAME; then
    echo_success "Service started successfully"
else
    echo_error "Service failed to start"
    systemctl status $SERVICE_NAME
    exit 1
fi

################################################################################
# Setup Nginx reverse proxy (optional)
################################################################################

if command -v nginx &> /dev/null; then
    echo_info "Configuring Nginx reverse proxy..."
    
    if [ -f "/tmp/url-resolver/deploy/nginx/$NGINX_CONF" ]; then
        cp /tmp/url-resolver/deploy/nginx/$NGINX_CONF /etc/nginx/sites-available/
        
        # Create symbolic link if doesn't exist
        if [ ! -L "/etc/nginx/sites-enabled/$NGINX_CONF" ]; then
            ln -s /etc/nginx/sites-available/$NGINX_CONF /etc/nginx/sites-enabled/
        fi
        
        # Test Nginx configuration
        if nginx -t; then
            systemctl reload nginx
            echo_success "Nginx configured and reloaded"
        else
            echo_error "Nginx configuration test failed"
        fi
    fi
fi

################################################################################
# Verify Redis connection
################################################################################

echo_info "Verifying Redis connection..."

if redis-cli ping &> /dev/null; then
    echo_success "Redis is running"
else
    echo_error "Redis is not running. Please start Redis service."
    exit 1
fi

################################################################################
# Health check
################################################################################

echo_info "Running health check..."
sleep 2

if curl -f http://localhost:8000/health &> /dev/null; then
    echo_success "Health check passed"
else
    echo_error "Health check failed"
    exit 1
fi

################################################################################
# Deployment summary
################################################################################

echo ""
echo_success "Deployment completed successfully!"
echo ""
echo "Service Status:"
systemctl status $SERVICE_NAME --no-pager | head -n 5
echo ""
echo "Useful commands:"
echo "  View logs:         journalctl -u $SERVICE_NAME -f"
echo "  Restart service:   systemctl restart $SERVICE_NAME"
echo "  Stop service:      systemctl stop $SERVICE_NAME"
echo "  Service status:    systemctl status $SERVICE_NAME"
echo ""
echo "API Endpoints:"
echo "  Health:            http://localhost:8000/health"
echo "  API Docs:          http://localhost:8000/docs"
echo "  Resolve:           POST http://localhost:8000/api/v1/resolve"
echo ""
