# NEXAPLYX AI privacy notice

The desktop app and paired local web workspace store candidate profiles, imported and generated resumes, generated cover letters, job history, and application evidence in the Windows user's local application data folder. These files rely on Windows filesystem permissions. Windows Credential Manager stores the configured Gemini key and Gmail OAuth credential separately.

When you start job preparation with Gemini configured, the local agent sends posting text and verified profile facts to Google for analysis. Review profile facts before verifying them. Gemini usage and billing follow the settings of the Google project that owns the API key.

Connecting Gmail grants the app read-only Gmail access through Google's consent flow. Email Center requests your account address and headers from matching recruitment messages when you open the inbox. Disconnect Gmail to remove the locally stored credential. Manage Google's grant in your Google Account.

The Chrome extension sends the current tab's URL when you choose to start a job. The local agent returns setup readiness and limited job status. The extension stores its pairing session in Chrome session storage. Revoke Chrome sessions in desktop settings to disconnect paired extensions.

The standalone hosted web tracker stores profile and tracking data in browser local storage. Public posting lookups send the URL you enter to the hosted service. Clear site data for the tracker origin to remove its browser records. Uninstalling the Windows app leaves its application data folder and stored credentials in place.

Encrypted profile exports contain the saved name, email, facts, and preferences. The app encrypts the file locally using the supplied passphrase. Keep the passphrase separately from the exported file. Importing opens an editable copy for review and saving.
