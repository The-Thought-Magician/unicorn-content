# User reported someone remoted into his virtual machine

## Post Information
**Source**: https://reddit.com/r/cybersecurity/comments/1nd6dfi/user_reported_someone_remoted_into_his_virtual/
**Subreddit**: r/cybersecurity
**Author**: u/lokkomoco
**Posted**: 2025-09-10T06:02:37

## Engagement Metrics
**Score**: 8 (84% upvoted)
**Comments**: 8
**Relevance Score**: 3.9

## Post Content
Hi Everyone,

One of our users reported that while his workstation was in sleep state, it turned itself on and looked like someone was navigating through some excel files. He reported that this happened for like 15-30 seconds. User primarily works on a windows virtual desktop and it is being monitored by Defender for Endpoint. 

My colleagues where first to respond and have tried to reach out to the user but he was unreachable. They did check on the security event log and did not see any logins besides service accounts. His office 365 activity was also checked from the Defender activity portal and Entra ID. 

I first ran a full scan for his virtual machine from the defender portal and it did not came back with anything. Checked the TerminalServices-LocalSessionManager event logs for both the local and virtual machine but only user's account was seen to login. Can't get the network information from the logins since it was unavailable. 

No other remote connection program was installed besides remote desktop and screenconnect both for the local and virtual machine. Have checked on the scheduled task, startup programs and processes but nothing really stood out to be malicious. My seniors checked on the firewall logs and they weren't able to detect suspicious connections either. 

Considered someone from IT logged accidentally and tried to review the application logs to see if anyone have logged in with screenconnect within the time user reported but none was observed. Even looked for cleared log events but none have been found. Not sure if this could be caused by faulty hardware since user said that it was shifting through excel tabs.

I know this should have been done in the first place but i have suggested that a malwarebytes/hitmanpro scan should be done on the local and virtual machine to rule out any undetected malware. My boss doesn't really like me reaching out to client or remoting in to their workstation yet since we have someone from the team that does that and I'm the one with the least experience. Can only remote in via the backstage feature in ConnectWise Automate with limited access. 

May I please know what else to check or if I'm missing anything? Really appreciate for any help. I've been at this for already for more than a week and can't find anything. 

 

## Business Analysis
**Opportunity Type**: general
**Engagement Multiplier**: 1.3

---
*Enhanced scraping with business relevance analysis*
