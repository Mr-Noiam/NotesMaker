#!/bin/bash
# First-time Gmail login script
# Run this to login to Gmail and save the Chrome profile

set -e

echo "================================"
echo "First-Time Gmail Login Setup"
echo "================================"
echo ""
echo "This script will open a Chrome browser window."
echo "You need to:"
echo "1. Login to the bot's Gmail account"
echo "2. Close the browser when done"
echo "3. The profile will be saved automatically"
echo ""
echo "Press Enter to continue..."
read

# Run headless=false to show the browser
docker-compose run --rm \
    -e HEADLESS=false \
    -e DISPLAY=$DISPLAY \
    -v /tmp/.X11-unix:/tmp/.X11-unix \
    meeting-bot \
    node -e "
const puppeteer = require('puppeteer-extra');
const StealthPlugin = require('puppeteer-extra-plugin-stealth');
puppeteer.use(StealthPlugin());

(async () => {
    const browser = await puppeteer.launch({
        headless: false,
        userDataDir: '/app/profile',
        args: ['--no-sandbox', '--disable-setuid-sandbox']
    });

    const page = await browser.newPage();
    await page.goto('https://accounts.google.com');

    console.log('');
    console.log('===========================================');
    console.log('Please login to Gmail in the browser window');
    console.log('Close the browser when done to save profile');
    console.log('===========================================');

    // Wait for browser to be closed
    await new Promise(resolve => {
        browser.on('disconnected', resolve);
    });

    console.log('Profile saved!');
})();
"

echo ""
echo "Profile saved! You can now run docker-compose up -d"
