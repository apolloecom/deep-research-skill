#!/usr/bin/env bash
set -euo pipefail

# ============================================================
# Deep Research Skill - Installer
# Installs the skill globally for Claude Code
# ============================================================

SKILL_DIR="$HOME/.claude/skills/deep-research"
CONFIG_DIR="$HOME/.config/deep-research"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "  ____                    ____                              _     "
echo " |  _ \  ___  ___ _ __   |  _ \ ___  ___  ___  __ _ _ __ ___| |__  "
echo " | | | |/ _ \/ _ \ '_ \  | |_) / _ \/ __|/ _ \/ _\` | '__/ __| '_ \ "
echo " | |_| |  __/  __/ |_) | |  _ <  __/\__ \  __/ (_| | | | (__| | | |"
echo " |____/ \___|\___| .__/  |_| \_\___||___/\___|\__,_|_|  \___|_| |_|"
echo "                 |_|                                                "
echo -e "${NC}"
echo -e "${GREEN}Deep Research Skill Installer${NC}"
echo "============================================"
echo ""

# --- Step 1: Create skill directory ---
echo -e "${BLUE}[1/4]${NC} Creating skill directory..."
if [ -d "$SKILL_DIR" ]; then
    echo -e "  ${YELLOW}Warning:${NC} $SKILL_DIR already exists."
    read -p "  Overwrite? (y/N): " OVERWRITE
    if [[ ! "$OVERWRITE" =~ ^[Yy]$ ]]; then
        echo -e "  ${RED}Aborted.${NC}"
        exit 1
    fi
    rm -rf "$SKILL_DIR"
fi
mkdir -p "$SKILL_DIR"

# --- Step 2: Copy files ---
echo -e "${BLUE}[2/4]${NC} Copying skill files..."
cp -r "$SCRIPT_DIR/.claude-plugin" "$SKILL_DIR/"
cp -r "$SCRIPT_DIR/skills" "$SKILL_DIR/"
echo -e "  ${GREEN}Copied to${NC} $SKILL_DIR"

# --- Step 3: Setup config directory ---
echo -e "${BLUE}[3/4]${NC} Setting up configuration..."
mkdir -p "$CONFIG_DIR"

if [ -f "$CONFIG_DIR/.env" ]; then
    echo -e "  ${GREEN}Config found:${NC} $CONFIG_DIR/.env"
else
    cp "$SCRIPT_DIR/.env.example" "$CONFIG_DIR/.env"
    echo -e "  ${YELLOW}Created:${NC} $CONFIG_DIR/.env (empty template)"
    echo -e "  ${YELLOW}Action needed:${NC} Add your API keys to $CONFIG_DIR/.env"
fi

# --- Step 4: Verify installation ---
echo -e "${BLUE}[4/4]${NC} Verifying installation..."

ERRORS=0

# Check SKILL.md exists
if [ -f "$SKILL_DIR/skills/deep-research/SKILL.md" ]; then
    echo -e "  ${GREEN}SKILL.md${NC} ............. OK"
else
    echo -e "  ${RED}SKILL.md${NC} ............. MISSING"
    ERRORS=$((ERRORS + 1))
fi

# Check scripts
for script in utils.py search_hackernews.py search_reddit.py search_youtube.py search_tiktok.py search_instagram.py search_x.mjs; do
    if [ -f "$SKILL_DIR/skills/deep-research/scripts/$script" ]; then
        echo -e "  ${GREEN}$script${NC} ... OK"
    else
        echo -e "  ${RED}$script${NC} ... MISSING"
        ERRORS=$((ERRORS + 1))
    fi
done

# Check prompts
for prompt in shared.md scout.md search-agent.md; do
    if [ -f "$SKILL_DIR/skills/deep-research/prompts/$prompt" ]; then
        echo -e "  ${GREEN}$prompt${NC} ........... OK"
    else
        echo -e "  ${RED}$prompt${NC} ........... MISSING"
        ERRORS=$((ERRORS + 1))
    fi
done

# Check plugin manifest
if [ -f "$SKILL_DIR/.claude-plugin/plugin.json" ]; then
    echo -e "  ${GREEN}plugin.json${NC} ......... OK"
else
    echo -e "  ${RED}plugin.json${NC} ......... MISSING"
    ERRORS=$((ERRORS + 1))
fi

echo ""

# --- Quick test ---
echo -e "${BLUE}Running quick test...${NC}"
if command -v python3 &> /dev/null; then
    TEST_OUTPUT=$(python3 "$SKILL_DIR/skills/deep-research/scripts/search_hackernews.py" "test" 2>&1 | head -1)
    if echo "$TEST_OUTPUT" | grep -q '"source"'; then
        echo -e "  ${GREEN}HackerNews search:${NC} working"
    else
        echo -e "  ${YELLOW}HackerNews search:${NC} unexpected output"
    fi
else
    echo -e "  ${YELLOW}Python 3 not found.${NC} Scripts require Python 3."
fi

if command -v node &> /dev/null; then
    echo -e "  ${GREEN}Node.js:${NC} $(node --version) found"
else
    echo -e "  ${YELLOW}Node.js not found.${NC} X/Twitter search requires Node.js."
fi

# --- Summary ---
echo ""
echo "============================================"
if [ $ERRORS -eq 0 ]; then
    echo -e "${GREEN}Installation complete!${NC}"
else
    echo -e "${RED}Installation completed with $ERRORS error(s).${NC}"
fi
echo ""
echo "Next steps:"
echo -e "  1. Add your API keys to ${YELLOW}$CONFIG_DIR/.env${NC}"
echo -e "  2. In Claude Code, use: ${BLUE}/research <topic>${NC}"
echo ""
echo "Without API keys, Web + HackerNews work out of the box."
echo "With a ScrapeCreators key, all 7 sources activate."
echo "============================================"
