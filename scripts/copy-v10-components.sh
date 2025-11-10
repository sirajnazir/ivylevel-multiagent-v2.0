#!/bin/bash

# V10 Component Copy Script
# Automatically copies and adapts v10 components for v1.0 platform
# Date: January 9, 2025

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
V10_PATH="${1:-/path/to/v10/frontend}"  # First argument or default
V1_PATH="/Users/snazir/new-ivylevel-multiagent-platform-v1.0/frontend"

echo "🚀 V10 Component Copy Script"
echo "=============================="
echo ""

# Check if V10 path exists
if [ ! -d "$V10_PATH" ]; then
    echo -e "${RED}❌ Error: V10 path not found: $V10_PATH${NC}"
    echo ""
    echo "Usage: $0 /path/to/v10/frontend"
    echo "Example: $0 /Users/snazir/ivylevel-v10/frontend"
    exit 1
fi

echo "Source: $V10_PATH"
echo "Destination: $V1_PATH"
echo ""

# Function to copy file with status
copy_file() {
    local source="$1"
    local dest="$2"

    if [ -f "$source" ]; then
        cp "$source" "$dest"
        echo -e "${GREEN}✓${NC} Copied: $(basename $dest)"
    else
        echo -e "${YELLOW}⚠${NC}  Not found: $(basename $source)"
    fi
}

# Function to create directory if not exists
ensure_dir() {
    local dir="$1"
    if [ ! -d "$dir" ]; then
        mkdir -p "$dir"
        echo -e "${GREEN}✓${NC} Created directory: $dir"
    fi
}

# ===== PART 1: Visualization Components =====
echo ""
echo "📊 Copying Visualization Components..."
echo "--------------------------------------"

ensure_dir "$V1_PATH/components/visualizations"

copy_file "$V10_PATH/components/visualizations/IvyScoreCard.tsx" \
          "$V1_PATH/components/visualizations/IvyScoreCard.tsx"
copy_file "$V10_PATH/components/visualizations/CircularProgress.tsx" \
          "$V1_PATH/components/visualizations/CircularProgress.tsx"
copy_file "$V10_PATH/components/visualizations/ProgressTracker.tsx" \
          "$V1_PATH/components/visualizations/ProgressTracker.tsx"

# ===== PART 2: Layout Components =====
echo ""
echo "🎨 Copying Layout Components..."
echo "-------------------------------"

ensure_dir "$V1_PATH/components/layout"

copy_file "$V10_PATH/components/layout/UnifiedHeader.tsx" \
          "$V1_PATH/components/layout/UnifiedHeader.tsx"
copy_file "$V10_PATH/components/layout/Frame.tsx" \
          "$V1_PATH/components/layout/Frame.tsx"
copy_file "$V10_PATH/components/layout/LogoutButton.tsx" \
          "$V1_PATH/components/layout/LogoutButton.tsx"

# ===== PART 3: Icon Components =====
echo ""
echo "🎭 Copying Icon Components..."
echo "-----------------------------"

ensure_dir "$V1_PATH/components/icons"

copy_file "$V10_PATH/components/icons/Icons.tsx" \
          "$V1_PATH/components/icons/Icons.tsx"

# ===== PART 4: Dashboard Components =====
echo ""
echo "📈 Copying Dashboard Components..."
echo "----------------------------------"

ensure_dir "$V1_PATH/components/dashboard"

copy_file "$V10_PATH/components/dashboard/StudentDashboard.tsx" \
          "$V1_PATH/components/dashboard/StudentDashboard.tsx"
copy_file "$V10_PATH/components/dashboard/RoleBasedDashboard.tsx" \
          "$V1_PATH/components/dashboard/RoleBasedDashboard.tsx"

# ===== PART 5: Auth Components =====
echo ""
echo "🔐 Copying Auth Components..."
echo "-----------------------------"

ensure_dir "$V1_PATH/components/auth"

# List of auth files to copy (excluding AuthContext which we already have)
AUTH_FILES=(
    "AuthGuard.tsx"
    "ProtectedRoute.tsx"
    "RoleGuard.tsx"
    "RoleBasedComponent.tsx"
    "ProfileSettings.tsx"
    "AccountSettings.tsx"
    "SessionSettings.tsx"
    "SessionMonitor.tsx"
)

for file in "${AUTH_FILES[@]}"; do
    copy_file "$V10_PATH/components/auth/$file" \
              "$V1_PATH/components/auth/$file"
done

# ===== PART 6: Card Components =====
echo ""
echo "🃏 Copying Card Components..."
echo "----------------------------"

ensure_dir "$V1_PATH/components/cards"

copy_file "$V10_PATH/components/cards/ServiceCard.tsx" \
          "$V1_PATH/components/cards/ServiceCard.tsx"
copy_file "$V10_PATH/components/cards/PassionCard.tsx" \
          "$V1_PATH/components/cards/PassionCard.tsx"
copy_file "$V10_PATH/components/cards/IdentityCard.tsx" \
          "$V1_PATH/components/cards/IdentityCard.tsx"
copy_file "$V10_PATH/components/cards/AptitudeCard.tsx" \
          "$V1_PATH/components/cards/AptitudeCard.tsx"

# ===== PART 7: Primitive Components =====
echo ""
echo "🧩 Copying Primitive Components..."
echo "----------------------------------"

ensure_dir "$V1_PATH/components/primitives"

if [ -d "$V10_PATH/components/primitives" ]; then
    cp -r "$V10_PATH/components/primitives/"* "$V1_PATH/components/primitives/" 2>/dev/null || true
    echo -e "${GREEN}✓${NC} Copied all primitive components"
else
    echo -e "${YELLOW}⚠${NC}  Primitives directory not found in v10"
fi

# ===== PART 8: Update Import Paths =====
echo ""
echo "🔧 Updating Import Paths..."
echo "--------------------------"

if command -v sed &> /dev/null; then
    echo "Updating AuthContext imports..."
    find "$V1_PATH/components" -type f -name "*.tsx" -exec sed -i '' 's/@\/contexts\/AuthContext/@\/lib\/auth\/AuthContext/g' {} + 2>/dev/null || true

    echo "Updating UI component imports..."
    find "$V1_PATH/components" -type f -name "*.tsx" -exec sed -i '' 's/@\/components\/ui/@\/components\/primitives/g' {} + 2>/dev/null || true

    echo -e "${GREEN}✓${NC} Import paths updated"
else
    echo -e "${YELLOW}⚠${NC}  sed not available, skipping automatic import path updates"
    echo "   Please manually update imports from @/contexts/AuthContext to @/lib/auth/AuthContext"
fi

# ===== PART 9: Verification =====
echo ""
echo "✅ Verification..."
echo "-----------------"

COPIED=0
MISSING=0

CRITICAL_FILES=(
    "components/visualizations/IvyScoreCard.tsx"
    "components/visualizations/CircularProgress.tsx"
    "components/layout/UnifiedHeader.tsx"
    "components/layout/Frame.tsx"
    "components/icons/Icons.tsx"
)

for file in "${CRITICAL_FILES[@]}"; do
    if [ -f "$V1_PATH/$file" ]; then
        ((COPIED++))
        echo -e "${GREEN}✓${NC} $file"
    else
        ((MISSING++))
        echo -e "${RED}✗${NC} $file"
    fi
done

echo ""
echo "Summary:"
echo "--------"
echo "Files verified: $COPIED copied, $MISSING missing"

if [ $MISSING -eq 0 ]; then
    echo -e "${GREEN}✨ All critical files copied successfully!${NC}"
else
    echo -e "${YELLOW}⚠  Some files are missing. Check the v10 path.${NC}"
fi

# ===== PART 10: Next Steps =====
echo ""
echo "📋 Next Steps:"
echo "-------------"
echo "1. Review copied files for any v10-specific code"
echo "2. Test compilation: cd frontend && npm run build"
echo "3. Update navigation in UnifiedHeader.tsx"
echo "4. Test auth flows"
echo "5. Test visualizations"
echo ""
echo "Import path changes to verify:"
echo "  • @/contexts/AuthContext → @/lib/auth/AuthContext"
echo "  • @/components/ui → @/components/primitives"
echo ""
echo "🎉 Copy script complete!"
