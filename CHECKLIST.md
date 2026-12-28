# Before you apply the fix: 10 questions

For use during an incident, before a rollback, restart, failover or "turn it back on". Each question comes from a real outage where recovery made things worse.

1. **Can the old version read what the new version wrote?**
   CircleCI rolled back a field-type change. Data written between the two deploys became unreadable. ([2021](https://discuss.circleci.com/t/incident-report-november-8-2021-jobs-stuck-in-a-not-running-state/41890))
2. **Are we letting traffic back in small steps?**
   Slack raised its client limit too far in one step, and the database was overloaded again. ([2022](https://slack.engineering/slacks-incident-on-2-22-22/))
3. **Are the caches warm on the path we are switching to?**
   LaunchDarkly moved to an older path with cold caches, which set off a wave of SDK retries. ([2025](https://launchdarkly.com/blog/what-happened-what-we-learned-and-how-were-improving/))
4. **Did we test the fix the way a customer would use it?**
   Azure tested its fix on one server but not the network connection to its VMs. The rollout disconnected VMs that had been healthy. ([2012](https://azure.microsoft.com/en-us/blog/summary-of-windows-azure-service-disruption-on-feb-29th-2012/))
5. **Is one person coordinating the changes?**
   Cloudflare engineers reverted each other's reverts, and the problem kept coming back. ([2022](https://web.archive.org/web/20220621124002/https://blog.cloudflare.com/cloudflare-outage-on-june-21-2022/))
6. **Does our recovery tool need the thing that is broken?**
   GitHub ran a DNS deploy that itself needed working DNS, and it produced corrupted zone files. ([report](https://github.blog/news-insights/the-library/dns-outage-post-mortem/))
7. **Are we sure enough of the cause to restart something healthy?**
   CircleCI restarted DNS components while still looking for the cause, and DNS resolution failed completely. ([2023](https://status.circleci.com/incidents/dcqb3fykhgvg))
8. **Will the recovery itself hit a limit or quota?**
   Slack launched many servers at once and hit an open-files limit and an AWS quota. ([2021](https://slack.engineering/slacks-outage-on-january-4th-2021/))
9. **If we move traffic, does the problem move with it?**
   Cloudflare's traffic manager moved requests away from failing data centers. Those requests were the cause, so the next ones failed too. ([2024](https://blog.cloudflare.com/cloudflare-incident-on-june-20-2024/))
10. **Do we know exactly what is running on every machine?**
    Knight Capital removed the new code from the correctly updated servers, which left the faulty old code running. ([2012, second-hand account](https://dougseven.com/2014/04/17/knightmare-a-devops-cautionary-tale/))
