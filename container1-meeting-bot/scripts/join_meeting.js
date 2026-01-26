const puppeteer = require('puppeteer-extra');
const StealthPlugin = require('puppeteer-extra-plugin-stealth');
const path = require('path');
const fs = require('fs');

puppeteer.use(StealthPlugin());

class MeetingBot {
    constructor(options = {}) {
        this.profilePath = options.profilePath || '/app/profile';
        this.headless = options.headless !== false;
        this.browser = null;
        this.page = null;
        this.meetingUrl = null;
        this.isInMeeting = false;
    }

    async initialize() {
        console.log('[Bot] Initializing browser...');

        const launchOptions = {
            headless: this.headless ? 'new' : false,
            executablePath: process.env.PUPPETEER_EXECUTABLE_PATH || '/usr/bin/chromium-browser',
            userDataDir: this.profilePath,
            args: [
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage',
                '--disable-accelerated-2d-canvas',
                '--disable-gpu',
                '--window-size=1920,1080',
                '--use-fake-ui-for-media-stream',
                '--use-fake-device-for-media-stream',
                '--autoplay-policy=no-user-gesture-required',
                '--disable-blink-features=AutomationControlled',
                '--disable-infobars',
                '--enable-features=NetworkService,NetworkServiceInProcess',
                '--allow-running-insecure-content',
            ],
            ignoreDefaultArgs: ['--mute-audio'],
        };

        this.browser = await puppeteer.launch(launchOptions);
        this.page = await this.browser.newPage();

        await this.page.setViewport({ width: 1920, height: 1080 });
        await this.page.setUserAgent(
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        );

        // Grant permissions
        const context = this.browser.defaultBrowserContext();
        await context.overridePermissions('https://meet.google.com', [
            'microphone',
            'camera',
            'notifications'
        ]);

        console.log('[Bot] Browser initialized successfully');
    }

    async joinMeeting(meetingUrl, botName = 'Notes Bot') {
        this.meetingUrl = meetingUrl;
        console.log(`[Bot] Joining meeting: ${meetingUrl}`);

        try {
            await this.page.goto(meetingUrl, {
                waitUntil: 'networkidle2',
                timeout: 60000
            });

            // Wait for page to load
            await this.delay(3000);

            // Check if we need to sign in
            const signInRequired = await this.page.$('input[type="email"]');
            if (signInRequired) {
                console.log('[Bot] Sign-in required. Please ensure the profile is logged in.');
                throw new Error('Gmail sign-in required. Run setup first.');
            }

            // Turn off camera
            await this.turnOffCamera();
            await this.delay(1000);

            // Turn off microphone
            await this.turnOffMicrophone();
            await this.delay(1000);

            // Enter name if required
            await this.enterName(botName);
            await this.delay(1000);

            // Click "Join now" or "Ask to join"
            await this.clickJoinButton();

            this.isInMeeting = true;
            console.log('[Bot] Successfully joined the meeting!');

            return { success: true, message: 'Joined meeting successfully' };

        } catch (error) {
            console.error('[Bot] Error joining meeting:', error.message);
            return { success: false, message: error.message };
        }
    }

    async turnOffCamera() {
        try {
            // Multiple selectors for camera button
            const cameraSelectors = [
                '[data-is-muted="false"][aria-label*="camera"]',
                '[aria-label="Turn off camera"]',
                '[aria-label*="camera" i][data-is-muted="false"]',
                'button[aria-label*="Turn off camera"]',
            ];

            for (const selector of cameraSelectors) {
                const button = await this.page.$(selector);
                if (button) {
                    await button.click();
                    console.log('[Bot] Camera turned off');
                    return;
                }
            }

            // Try keyboard shortcut
            await this.page.keyboard.down('Control');
            await this.page.keyboard.press('e');
            await this.page.keyboard.up('Control');
            console.log('[Bot] Attempted to turn off camera via keyboard');

        } catch (error) {
            console.log('[Bot] Could not turn off camera:', error.message);
        }
    }

    async turnOffMicrophone() {
        try {
            // Multiple selectors for microphone button
            const micSelectors = [
                '[data-is-muted="false"][aria-label*="microphone"]',
                '[aria-label="Turn off microphone"]',
                '[aria-label*="microphone" i][data-is-muted="false"]',
                'button[aria-label*="Turn off microphone"]',
            ];

            for (const selector of micSelectors) {
                const button = await this.page.$(selector);
                if (button) {
                    await button.click();
                    console.log('[Bot] Microphone turned off');
                    return;
                }
            }

            // Try keyboard shortcut
            await this.page.keyboard.down('Control');
            await this.page.keyboard.press('d');
            await this.page.keyboard.up('Control');
            console.log('[Bot] Attempted to turn off microphone via keyboard');

        } catch (error) {
            console.log('[Bot] Could not turn off microphone:', error.message);
        }
    }

    async enterName(botName) {
        try {
            const nameInput = await this.page.$('input[aria-label="Your name"]');
            if (nameInput) {
                await nameInput.click({ clickCount: 3 });
                await nameInput.type(botName);
                console.log(`[Bot] Name entered: ${botName}`);
            }
        } catch (error) {
            console.log('[Bot] Name input not found or not required');
        }
    }

    async clickJoinButton() {
        const joinSelectors = [
            'button[aria-label="Join now"]',
            'button[aria-label="Ask to join"]',
            'span:has-text("Join now")',
            'span:has-text("Ask to join")',
            '[data-idom-class*="join"]',
        ];

        for (const selector of joinSelectors) {
            try {
                const button = await this.page.$(selector);
                if (button) {
                    await button.click();
                    console.log('[Bot] Clicked join button');
                    await this.delay(5000);
                    return;
                }
            } catch (e) {
                continue;
            }
        }

        // Try finding button by text content
        try {
            await this.page.evaluate(() => {
                const buttons = Array.from(document.querySelectorAll('button, span'));
                for (const btn of buttons) {
                    if (btn.textContent.includes('Join now') || btn.textContent.includes('Ask to join')) {
                        btn.click();
                        return true;
                    }
                }
                return false;
            });
            console.log('[Bot] Clicked join button via text search');
        } catch (error) {
            console.log('[Bot] Could not find join button');
        }
    }

    async waitForMeetingEnd(maxDuration = 7200000) {
        console.log(`[Bot] Waiting for meeting to end (max: ${maxDuration/1000/60} minutes)...`);

        const startTime = Date.now();

        while (this.isInMeeting && (Date.now() - startTime) < maxDuration) {
            try {
                // Check if we're still in the meeting
                const inMeeting = await this.page.evaluate(() => {
                    // Check for "You left the meeting" or similar messages
                    const leftMessage = document.body.innerText.includes('You left the meeting');
                    const returnHome = document.body.innerText.includes('Return to home screen');
                    return !leftMessage && !returnHome;
                });

                if (!inMeeting) {
                    console.log('[Bot] Meeting has ended');
                    this.isInMeeting = false;
                    break;
                }

                await this.delay(10000); // Check every 10 seconds
            } catch (error) {
                console.log('[Bot] Error checking meeting status:', error.message);
                await this.delay(10000);
            }
        }

        return {
            duration: Date.now() - startTime,
            endReason: this.isInMeeting ? 'timeout' : 'meeting_ended'
        };
    }

    async leaveMeeting() {
        console.log('[Bot] Leaving meeting...');
        try {
            // Try clicking leave button
            const leaveSelectors = [
                '[aria-label="Leave call"]',
                'button[aria-label*="Leave"]',
                '[data-tooltip*="Leave"]',
            ];

            for (const selector of leaveSelectors) {
                const button = await this.page.$(selector);
                if (button) {
                    await button.click();
                    console.log('[Bot] Clicked leave button');
                    this.isInMeeting = false;
                    return;
                }
            }

            // Keyboard shortcut as fallback
            await this.page.keyboard.down('Control');
            await this.page.keyboard.press('End');
            await this.page.keyboard.up('Control');

        } catch (error) {
            console.log('[Bot] Error leaving meeting:', error.message);
        }

        this.isInMeeting = false;
    }

    async close() {
        console.log('[Bot] Closing browser...');
        if (this.browser) {
            await this.browser.close();
        }
    }

    delay(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }

    getStatus() {
        return {
            isInMeeting: this.isInMeeting,
            meetingUrl: this.meetingUrl,
            browserOpen: this.browser !== null
        };
    }
}

// Export for use in API
module.exports = MeetingBot;

// Run standalone if called directly
if (require.main === module) {
    const meetingUrl = process.argv[2];

    if (!meetingUrl) {
        console.log('Usage: node join_meeting.js <meeting_url>');
        process.exit(1);
    }

    const bot = new MeetingBot({
        headless: process.env.HEADLESS !== 'false',
        profilePath: process.env.PROFILE_PATH || '/app/profile'
    });

    (async () => {
        try {
            await bot.initialize();
            const result = await bot.joinMeeting(meetingUrl);
            console.log('Join result:', result);

            if (result.success) {
                await bot.waitForMeetingEnd();
            }
        } catch (error) {
            console.error('Error:', error);
        } finally {
            await bot.close();
        }
    })();
}
