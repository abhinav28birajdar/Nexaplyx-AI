# NEXAPLYX AI privacy notice

The desktop app and paired local web workspace store candidate profiles, imported and generated resumes, generated cover letters, job history, and application evidence in the Windows user's local application data folder. These files rely on Windows filesystem permissions. Windows Credential Manager stores the configured Gemini key and Gmail OAuth credential separately.

When you start job preparation, Gemini receives the extracted public posting text. The desktop matches the returned requirements to verified profile facts locally. Gemini usage and billing follow the Google project that owns the API key.

Connecting Gmail grants the app read-only Gmail access through Google's consent flow. Email Center requests your account address and headers from matching recruitment messages when you open the inbox. Disconnect Gmail to remove the locally stored credential. Manage Google's grant in your Google Account.

The Chrome extension sends a job URL when you start a job. When you select a form action on the matching employer tab, the agent returns either the saved contact fields from that job's verified profile version or the job's generated resume PDF. A site can receive information as soon as a field changes or a file is selected. The extension stores pairing in Chrome session storage. Revoke Chrome sessions in desktop settings to disconnect paired extensions.

For authorized automatic submissions, the desktop sends the verified contact fields and generated PDFs requested by a supported employer form. The tracker stores the employer's application reference when one can be verified. The hosted tracker can open a draft URL in Chrome. You start the worker from the extension.

The standalone hosted web tracker stores profile and tracking data in browser local storage. Public posting lookups send the URL you enter to the hosted service. Clear site data for the tracker origin to remove its browser records. Uninstalling the Windows app leaves its application data folder and stored credentials in place.

Encrypted profile exports contain the saved contact fields, facts and preferences. The app encrypts the file locally using the supplied passphrase. Keep the passphrase separately from the exported file. Importing opens an editable copy for review and saving.
