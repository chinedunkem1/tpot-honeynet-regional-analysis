# Borrow Cloud Watching's Tests to Compare Two Regions

Your design (identical T-Pot on GCP in Iowa and Belgium, Cowrie plus Dionaea, 14 days, Mann-Whitney U, chi-square, Jaccard) sits between two bodies of work. The closest builds are descriptive: Kelly et al. ran T-Pot on GCP in a US and a European region, and Bove and Mueller and MURHCAD ran T-Pot across several regions, but none of the three tested anything. The only study that uses formal tests is Cloud Watching. It reports that US and EU regions rarely differ, while Asia-Pacific regions do. Four lessons follow. First, your test set is the right one; add Cramér's V and Bonferroni, and restrict chi-square to top-3 categories. Second, one network (Banatsync Srl) sent 37.2% of US and 56.3% of Europe Cowrie events, so every headline test needs a with/without-top-sources version. Third, your pattern of similar daily totals but different unique IPs per day matches the literature, but Europe's Dionaea mix (48% port 1433) does not match any Dionaea dataset in the notes. Fourth, several tempting claims have no source (Banatsync's reputation, "123456" as a Mirai password, EternalBlue), and the "linuxshell" values are better explained as loader commands than as guessed passwords. In the notes, no peer-reviewed study compares Dionaea between two regions of one provider with a significance test, so a careful version of your paper fills a real gap.

## Only a few studies resemble yours, and only one tests its differences

The table is sorted by relevance. Every row was opened in full per the notes, except Kempen et al. (a full-text extract of an arXiv preprint). Numbers are as extracted in the notes, so check them against the PDFs before quoting.

| Citation | Design | Duration | Stats used | Headline finding | Relevance |
|---|---|---|---|---|---|
| Kelly et al. 2021 [1] | T-Pot (Cowrie, Dionaea and seven more) on 6 VMs: GCP us-east4 and europe-west2, AWS x2, Azure East US and SE Asia | 3 weeks, May 2020 | None; descriptive | US-East attacks: GCP 581,116, Azure 340,735, AWS 248,144; SSH attacks infrequent in Europe; European GCP Dionaea over 1 million | Highest: same stack, provider and EU-vs-US contrast; no tests |
| Izhikevich et al. 2023 [2] | Cowrie-based GreyNoise and Honeytrap sensors, 5 clouds, 23 countries, plus university networks and a telescope | One week (July 2021) plus checks | Chi-square on top-3 values, Bonferroni, Cramér's V; Mann-Whitney U; KS | Attackers do not discriminate between US or EU sub-regions but do in Asia-Pacific; 50% of US and 53% of EU region pairs differed in top-3 HTTP payloads vs 80% of APAC pairs | High: the statistical template |
| Kempen et al. 2026 [3] | Passive sensors, 5 providers, one VM per region | 5-23 Apr 2025 | Jaccard on source IPs, OLS, Pearson | Jaccard 0.346 for regions of one provider vs 0.293 for providers in one region; background depends more on provider than geography | High: Jaccard benchmark; preprint, flow data not Cowrie |
| MURHCAD [4] | T-Pot CE (Cowrie, Dionaea, SentryPeer), 4 Azure regions | 72 hours, June 2025 | None | 132,425 events, 2,438 IPs; one IP gave 18,561 events | High on software, weak on duration |
| Bove and Mueller 2019 [5] | T-Pot 17.10, 5 servers on AWS, Azure, GCP, including Europe | 63 days, 2018 | None | GCP 5.29M > AWS 4.12M > Azure 2.97M connections; one Chinese IP gave 12.53% | Medium-high: heavy hitter, regions confounded with providers |
| Shamsi et al. [6] | Cowrie in AWS N. Virginia, London, Singapore | Apr 2019-Jan 2021, with downtime | Jaccard distance, Venn overlap, clustering; no tests | Unique IPs 46,028 / 31,862 / 30,797; many IPs seen in one region only | Medium-high: Cowrie unique-IP gap |
| Valeros et al. [7] | 8 identical passive DigitalOcean VPSs | 40 days, 2021 | Descriptive | 75.80% of attackers hit only one site; Frankfurt flows about 4x Amsterdam | Medium: low cross-site overlap |
| Machmeier [8] | One T-Pot on a university cloud | 3 weeks | None | Dionaea logged 2,368 attacks behind a firewall, 213,053 without | Medium: Dionaea exposure |
| Favale et al. [10] | T-Pot 20.06 on 8 campus IPs | About 5 months | Overlap coefficient | SMB 30,854 senders vs MSSQL 7,119 | Medium: SMB/MSSQL mix, single site |
| Sophos [9] | One SSH honeypot in each of 10 AWS regions | 30 days, 2019 | None | About 313K to over 950K attempts per region; first attempt 52 s to 1 h 45 min after launch | Medium: time to first event; vendor report |
| Unit 42 [11] | 320 honeypots (SSH, Samba, Postgres, RDP) across NA, APAC, EU | 30 days, 2021 | Descriptive | SSH attacks on APAC honeypots 50% above NA and 263% above EU | Low-medium: Europe lower; industry blog |

Two limits cut across the table. Every study with a regional claim has one instance per region or confounds region with provider, so region is confounded with that instance's IP history; Cloud Watching shows 44% of neighbouring SSH/22 services differ in top-3 ASes ([Izhikevich et al.](https://arxiv.org/html/2309.13471v2)). Also, the notes found no study of GCP us-central1 against europe-west1, and none of the opened papers discusses recycled cloud IPs.

## What to borrow this week

**Statistics.** Report Cramér's V next to every chi-square. With 284,343 to 392,188 Cowrie events per region, nearly any category difference is significant, and Cloud Watching reads V against degrees of freedom because the same V means different effects at different table sizes ([Izhikevich et al.](https://arxiv.org/html/2309.13471v2)). Build each table from the union of each region's top-3 values (ASN, country, username, password, Dionaea port); the authors chose top-3 to avoid near-zero cells. Aim for expected counts of at least 5 ([McDonald](https://www.biostathandbook.com/gtestgof.html)). Count your tests, then Bonferroni-correct alpha across all of them (Holm is a milder alternative, my suggestion). Events from one IP are not independent, so repeat each table counting unique IPs per category.

For heavy hitters, run each headline test twice: all data, and without Banatsync and the top-N IPs. No opened source prescribes this exact step. The nearest precedents are Cloud Watching's top-3 restriction and Machmeier's exclusion of research scanners, so label it your sensitivity analysis. Add a log-log CCDF of events per IP and report medians beside means (Shamsi et al. found a mean of 75.95 sessions per IP against a median of 2 ([Shamsi et al.](https://arxiv.org/pdf/2206.13614))). Do not fit a power law by least squares; Clauset et al. say it can be badly wrong (abstract only).

With 14 daily values per region, Mann-Whitney has little power. Your p = 0.37 and 0.32 mean "no difference detected", not "equivalent". Add a rank-biserial or Hodges-Lehmann effect size with a bootstrap CI. Both VMs ran the same days, so a paired Wilcoxon on day-wise differences is a sensible addition (my inference; no source uses it). Do not treat 336 hourly counts as independent, because they are autocorrelated. For the correlations, add Spearman and a CI. By my calculation, r = 0.35 with 14 days has p of about 0.22, and r = -0.05 has p of about 0.87.

For Jaccard, compute it on source-IP sets per honeypot, per day and overall, and add the overlap coefficient (intersection over the smaller set), as [Favale et al.](https://iris.polito.it/bitstream/11583/2969569/3/Honeypots_l7.pdf) do, because your sets differ in size. Compare with Kempen et al.'s 0.346 and 0.293 ([Kempen et al.](https://arxiv.org/html/2609.21790)) cautiously, since theirs are passive sensors on five providers. A second version restricted to IPs above an activity threshold is useful, because heavy senders may overlap more than the long tail.

**Enrichment.** Triage IPs by event count. GreyNoise Community gives 50 lookups per week with a business email, 10 per day unauthenticated, and Gmail or Hotmail registrations get no key ([GreyNoise docs](https://docs.greynoise.io/docs/using-the-greynoise-community-api)); use it for the top 50 IPs a week. AbuseIPDB allows 1,000 checks and 5 blacklist downloads per day ([AbuseIPDB docs](https://docs.abuseipdb.com/)); the table is not labelled "free", so confirm your account's limit. Your IP sets total roughly 10,000 before de-duplication, so check the busiest first. VirusTotal's public API allows 4 requests per minute and 500 per day, non-commercial ([VirusTotal docs](https://docs.virustotal.com/reference/public-vs-premium-api)); MalwareBazaar needs a free key and publishes no rate limit ([MalwareBazaar](https://bazaar.abuse.ch/api/)). Hash captured files with SHA-256, query MalwareBazaar first, and record lookup dates because labels drift. Label benign scanners first. Leave unresolved IPs as "unknown" and report how many there are, since GreyNoise left 78% of its 2022 scanning IPs unknown ([Izhikevich et al.](https://arxiv.org/html/2309.13471v2)). Treat AbuseIPDB scores as report volume, not truth: consensus filtering cut one study's listing rates from 98% and 68% to 25% and 18% ([arXiv 2308.08356](https://arxiv.org/pdf/2308.08356)).

**Time to first event.** Report it for both VMs, measured from the moment T-Pot and the firewall rules were live, not from VM creation. The benchmarks are Sophos at 52 seconds to 1 h 45 min ([Sophos](https://assets.sophos.com/X24WTUEQ/at/rgbjvgnx6qwwj7wvx764rmbn/sophos-exposed-cyberattacks-on-cloud-honeypots-wp.pdf)) and Orca's 4 minutes for SSH, which is secondary reporting of a vendor study ([TechTarget](https://www.techtarget.com/cybersecurity/news/366542352/Attackers-discovering-exposed-cloud-assets-within-minutes)).

**Ethics and presentation.** The Google Cloud AUP as fetched never mentions honeypots, bans malware distribution, spam and unlawful use, and permits suspension for violations ([Google Cloud AUP](https://cloud.google.com/terms/aup)). The fetched page showed a last-modified date of 12 October 2026, inside your window, so check which version applied and archive it. Describe your containment (default-deny egress, no UDP reflectors; Cloud Watching and Shamsi et al. did both), follow the Menlo Report's risk-benefit reasoning ([Menlo Report](https://www.caida.org/publications/papers/2012/menlo_report/menlo_report.pdf)), and check with your ethics office even if the answer is "not applicable". For presentation, show per-service breakdowns, because one component often dominates totals: Dionaea was 91% of attacks on Kelly et al.'s AWS deployment. Recompute totals from raw data; several published papers contain internal arithmetic conflicts.

## Your results match the literature on volume but not on Dionaea ports

**Volume and unique IPs.** Non-significant daily totals (p = 0.37 Cowrie, 0.32 Dionaea) fit Cloud Watching's finding that attackers do not discriminate between US and EU regions. Cowrie being heavier in the US (392,188 vs 284,343 events) agrees in direction with Kelly et al.'s finding that SSH attacks were infrequent in Europe and with Unit 42's EU deficit relative to APAC. Unique IPs differ more sharply: 3,990 vs 2,409 Cowrie IPs overall, and a daily median of 626 vs 395 (p < 0.001). Shamsi et al. saw the same direction between N. Virginia and London (46,028 vs 31,862, a 1.44 ratio against your 1.66), over a far longer period. The combination of equal volumes and different IP sets suggests a few heavy senders fill both sensors, which your data supports: Banatsync sent 145,921 events to the US VM and 159,995 to Europe. By my arithmetic, removing it leaves 246,267 US and 124,348 Europe Cowrie events, about 2:1. That is a hypothesis to test with the with/without analysis, not a result, because the notes give no daily series.

**Concentration.** Your top single IPs (9.9% US, 9.1% Europe) are below Bove and Mueller's 12.53% ([Bove and Mueller](https://faui1-files.cs.fau.de/public/publications/investigating-attacks-cloud.pdf)) and MURHCAD's one IP at 14.0% of events by my arithmetic from the counts, though the notes say about 15% ([MURHCAD](https://arxiv.org/html/2601.05813v1)). The network-level shares are not comparable to anything in the notes; Cloud Watching's top-3 ASes carry about 37% per sensor, a different dataset. A single network supplying 56.3% is unusual enough that you should verify the ASN mapping before building an argument on it.

**Correlation and overlap.** Weak cross-region correlation (Cowrie r = 0.35, Dionaea r = -0.05) fits low cross-site overlap: 75.80% of Hornet 40 attackers hit one of eight sites ([Valeros et al.](https://arxiv.org/pdf/2305.01346)). With n = 14, neither r is distinguishable from zero, so write "weak or no correlation".

**Dionaea.** Europe's 48% port 1433 and 26% port 445 differs from other datasets in the notes. DORA saw ports 23 (7,988) and 445 (6,898) well above 1433 (1,623) ([Hartinah et al.](https://aip.vse.cz/pdfs/aip/2025/03/11.pdf)), and Favale et al. saw SMB with 30,854 senders against 7,119 for MSSQL. HoneyDOC led on port 21 instead, so port mixes vary by network context. Find which sources drive Europe's 1433 share, and report the US mix next to it, which the notes do not give. Do not compare absolute counts across studies. Kelly et al.'s over 1 million European Dionaea attacks, Machmeier's 213,053 and your 62,143 events use different units, T-Pot versions and firewalls (Machmeier's results swung 90-fold with the firewall).

**Credentials and timing.** Root dominating matches SANS (root 48.49%, admin 3.76%, [La Grew](https://isc.sans.edu/diary/30188)) and Bove and Mueller. Your passwords `linuxshell` and `sh` match the Telnet pattern in Bove and Mueller, who list enable and shell as top usernames and system and sh as top passwords. Europe's first event at 27 minutes sits inside Sophos's range, but US timing is missing and the clock-start definition above matters.

## Claims to avoid or word carefully

The "linuxshell" values come first. Lingenfelter et al. report that Cowrie sessions that downloaded files began with command sequences such as "enable, system, linuxshell, shell, sh" (10,339 sessions) and "enable, system, shell, sh" (51,867), and describe these as initial commands in Mirai/Gafgyt-style loader sessions ([Lingenfelter et al.](https://par.nsf.gov/servlets/purl/10206353)). Of their 312 captured files, 236 were flagged Mirai by at least one VirusTotal engine and 6 Gafgyt. So `enable`, `system`, `shell`, `sh` and `linuxshell` are better explained as loader commands that Cowrie's Telnet login handler records as credentials (the notes' inference) than as guessed passwords. Your sequence "enable/system/sh/linuxshell" is not identical to any ordering in their table (the nearest, "enable, system, shell, sh, linuxshell", has 147 sessions), so say "resembles". Confirm in your own sessions that they are Telnet, in one session, and followed by downloads or commands. The notes disagree on this point: one search found no source for "linuxshell", another found it in Lingenfelter's table. The Lingenfelter reading is better supported; a blog tied the string to GPON, Zyxel and Netgear defaults, but it is low reliability.

| Claim | Problem in the notes | Safer wording |
|---|---|---|
| "123456 is a Mirai password" | One note's takeaway says so; its own inference and gaps say it was not confirmed. The Mirai paper's visible passwords are xc3511, vizxv, 888888, admin and root ([Antonakakis et al.](https://www.usenix.org/system/files/conference/usenixsecurity17/sec17-antonakakis.pdf)) | "A common weak password"; verify before tying it to Mirai |
| Port 445 traffic was EternalBlue | DORA names WannaCry (1,076 samples) and not EternalBlue; the sources lack EternalBlue-specific counts | "SMB probes consistent with worm-style scanning", unless Suricata or payload hashes show otherwise |
| Banatsync Srl is a malicious or bulletproof host | No credible report on it in the notes. An AbuseIPDB page that surfaced belongs to Tamatiya EOOD (AS50360), a different organisation | "Network X sent N events"; add your own whois/RIPE facts |
| Orion Network Limited, F.n.s. Holdings, PT. Eka Mas Republik, TechTies | Orion appears as both AS41564 and AS58065 on lookup sites; F.n.s. has one AbuseIPDB IP page showing 0% confidence; the other two have nothing | Describe volume only; confirm ASNs from your data |
| Time-to-first-attack "norms" | No peer-reviewed measurement. Unit 42's 184-minute SSH figure is time to compromise on weak credentials; Orca is secondary and involved published breadcrumbs | Report your measured gap with its definition; compare to Sophos only |
| Cloud X is more attacked than cloud Y | GCP ranked first in Kelly et al. and Bove and Mueller but the order of AWS and Azure flips; GreyNoise's 20.2% GCP share is vendor data | Claim only about your two GCP regions |
| Copying published numbers | Izhikevich: Shodan-leaked HTTP 15.7x vs 7.3x in another note, which the paper says some cells conflict with. Kelly: memory 6 GB in text vs 7.5-8 GB in table. Bove and Mueller: per-server totals sum to 18.5M vs 101,994,243 connections reported. Machmeier: daily average 29,840 vs about 28,940 | Recompute from raw data; cite only after checking the PDF |
| Europe is safer or quieter | Your daily totals do not differ significantly; one VM per region confounds region with IP history | "No significant difference in daily totals" |
| Results generalise to "the Internet" | Medium-interaction Cowrie is fingerprintable ([Vetterl and Clayton](https://www.usenix.org/conference/woot18/presentation/vetterl), abstract page) | Results describe what these two sensors saw |

Two citation traps remain. The Heidelberg thesis summarises Kelly's regions as East US, West Europe and Southeast Asia, which conflicts with Kelly's own Table 1 (GCP London), so cite Kelly directly. Brew and Ahene (2022), Sunada and Torii (2021) and the SANS "Flavor of Clouds" paper were seen only as abstracts or landing pages; do not cite their results.

## Conclusion

The literature gives your paper two defensible contributions: formal tests on a T-Pot multi-region design that earlier T-Pot studies left descriptive, and a Dionaea comparison with effect sizes. Your sharpest finding may be the dissociation between similar totals and different IP sets, which concentration by one network may explain. Treat that as the hypothesis the with/without analysis will test. Your unusual Dionaea port mix is the part nobody in the notes can corroborate, so describe it plainly, and show who sent it before explaining it.

## Sources

Items 1-12 were opened in full per the notes unless flagged. Fetched extracts were model-generated for some sources, so check quotes against the originals. Venues, DOIs and author lists are exactly as recorded in the notes; none has been supplemented.

[1] C. Kelly, N. Pitropakis, A. Mylonas, S. McKeown, and W. J. Buchanan, "A Comparative Analysis of Honeypots on Different Cloud Platforms," *Sensors*, vol. 21, no. 7, art. 2433, 2021, doi: 10.3390/s21072433. [Online]. Available: https://uhra.herts.ac.uk/id/eprint/9045/1/sensors_21_02433.pdf (also https://www.mdpi.com/1424-8220/21/7/2433)

[2] L. Izhikevich, M. Tran, M. Kallitsis, A. Fass, and Z. Durumeric, "Cloud Watching: Understanding Attacks Against Cloud-Hosted Services," in *Proc. ACM Internet Measurement Conf. (IMC '23)*, Montreal, Oct. 2023, doi: 10.1145/3618257.3624818. [Online]. Available: https://arxiv.org/html/2309.13471v2. (Read as arXiv v2. One note recorded the IMC venue as unverified in the fetched text; confirm against the published version.)

[3] Kempen et al., "A Multi-Cloud View of Internet Background Radiation," arXiv:2609.21790, Sept. 2026. [Online]. Available: https://arxiv.org/html/2609.21790 (abstract: https://arxiv.org/abs/2609.21790). (Preprint; full author list not recorded in the notes; read via an HTML extract because the PDF fetch returned empty.)

[4] Feito-Casares, Gomez-Talal, and Rojo-Alvarez, "Descriptor: Multi-Regional Cloud Honeypot Dataset (MURHCAD)," arXiv:2601.05813v1, Jan. 2026. [Online]. Available: https://arxiv.org/html/2601.05813v1. (Preprint; initials not recorded in the notes.)

[5] D. Bove and T. Mueller, "Investigating Characteristics of Attacks on Public Cloud Systems," in *2019 6th IEEE Int. Conf. Cyber Security and Cloud Computing (CSCloud)*, Paris, 2019, doi: 10.1109/CSCloud/EdgeCom.2019.00-13. [Online]. Available: https://faui1-files.cs.fau.de/public/publications/investigating-attacks-cloud.pdf. (Venue verified via the FAU CRIS record; the PDF itself does not state year or venue.)

[6] Z. Shamsi, D. Zhang, D. Kyoung, and A. Liu, "Measuring and Clustering Network Attackers using Medium-Interaction Honeypots," arXiv:2206.13614. [Online]. Available: https://arxiv.org/pdf/2206.13614. (No formal venue stated.)

[7] V. Valeros, M. Rigaki, and S. Garcia, "Attacker Profiling Through Analysis of Attack Patterns in Geographically Distributed Honeypots," arXiv:2305.01346, May 2023. [Online]. Available: https://arxiv.org/pdf/2305.01346. (No venue stated; notes flag some internally inconsistent figures.)

[8] S. Machmeier, "Honeypot Implementation in a Cloud Environment," M.Sc. thesis, Heidelberg Univ., 2022, arXiv:2301.00710. [Online]. Available: https://arxiv.org/pdf/2301.00710. (Read to character 100,000 of 108,772.)

[9] M. Boddy, "Exposed: Cyberattacks on Cloud Honeypots," Sophos, Apr. 8, 2019. [Online]. Available: https://assets.sophos.com/X24WTUEQ/at/rgbjvgnx6qwwj7wvx764rmbn/sophos-exposed-cyberattacks-on-cloud-honeypots-wp.pdf. (Vendor white paper, not peer-reviewed.)

[10] T. Favale, D. Giordano, I. Drago, and M. Mellia, "What Scanners do at L7? Exploring Horizontal Honeypots for Security Monitoring," in *IEEE EuroS&PW*, 2022, pp. 307-313, doi: 10.1109/EuroSPW55150.2022.00037. [Online]. Available: https://iris.polito.it/bitstream/11583/2969569/3/Honeypots_l7.pdf

[11] Unit 42, Palo Alto Networks, "Cloud Cybersecurity Research" (exposed services in public clouds), Nov. 22, 2021. [Online]. Available: https://unit42.paloaltonetworks.com/exposed-services-public-clouds/. (Industry blog; no limitations section; one note names the author as Jay Chen.)

[12] B. Lingenfelter, I. Vakilinia, and S. Sengupta, "Analyzing Variation Among IoT Botnets Using Medium Interaction Honeypots," 2020 (IEEE copyright; venue not stated in the fetched text). [Online]. Available: https://par.nsf.gov/servlets/purl/10206353

[13] M. Antonakakis et al., "Understanding the Mirai Botnet," in *26th USENIX Security Symp.*, Vancouver, Aug. 2017, pp. 1093-1110. [Online]. Available: https://www.usenix.org/system/files/conference/usenixsecurity17/sec17-antonakakis.pdf

[14] H. Hartinah, A. Syarwani, A. Ardiansyah, and I. Syamsuddin, "DORA: Dionaea Observation and Data Collection Analysis for Real-Time Cyberattack Surveillance and Threat Intelligence," *Acta Informatica Pragensia*, vol. 14, no. 3, pp. 474-488, 2025. [Online]. Available: https://aip.vse.cz/pdfs/aip/2025/03/11.pdf. (DOI not given: the two forms in the notes disagree. The paper has internal inconsistencies.)

[15] J. La Grew, "Common usernames submitted to honeypots," SANS Internet Storm Center, diary 30188, Sept. 5, 2023. [Online]. Available: https://isc.sans.edu/diary/30188

[16] D. Grant, "Honeypot Location Diversity and Data Quality," GreyNoise Labs, Oct. 6, 2023. [Online]. Available: https://www.labs.greynoise.io/grimoire/2023-10-06-honeypot-location-diversity/. (Vendor with commercial interest.)

[17] "Evaluating IP Blacklists Effectiveness," arXiv:2308.08356. [Online]. Available: https://arxiv.org/pdf/2308.08356. (Author list not recorded in the notes.)

[18] GreyNoise, "Using the GreyNoise Community API." [Online]. Available: https://docs.greynoise.io/docs/using-the-greynoise-community-api. (Free-tier terms may have changed.)

[19] AbuseIPDB, "API Documentation." [Online]. Available: https://docs.abuseipdb.com/

[20] VirusTotal, "Public vs Premium API." [Online]. Available: https://docs.virustotal.com/reference/public-vs-premium-api

[21] abuse.ch, "MalwareBazaar API." [Online]. Available: https://bazaar.abuse.ch/api/

[22] A. Culafi, "Attackers discovering exposed cloud assets within minutes," TechTarget, Jun. 20, 2023. [Online]. Available: https://www.techtarget.com/cybersecurity/news/366542352/Attackers-discovering-exposed-cloud-assets-within-minutes. (Secondary report of Orca Security's 2023 report; primary not opened.)

[23] Google Cloud, "Acceptable Use Policy." [Online]. Available: https://cloud.google.com/terms/aup. (Model-summarised fetch; date and clauses need direct verification.)

[24] M. Bailey, D. Dittrich, E. Kenneally, and D. Maughan, "The Menlo Report," *IEEE Security & Privacy*, 2012. [Online]. Available: https://www.caida.org/publications/papers/2012/menlo_report/menlo_report.pdf

[25] J. H. McDonald, "G-test of goodness-of-fit," *Handbook of Biological Statistics*. [Online]. Available: https://www.biostathandbook.com/gtestgof.html

[26] A. Clauset, C. R. Shalizi, and M. E. J. Newman, "Power-law distributions in empirical data," arXiv:0706.1062. [Online]. Available: https://arxiv.org/abs/0706.1062. (ABSTRACT-ONLY.)

[27] A. Vetterl and R. Clayton, "Bitter Harvest: Systematically Fingerprinting Low- and Medium-interaction Honeypots at Internet Scale," in *USENIX WOOT '18*, 2018. [Online]. Available: https://www.usenix.org/conference/woot18/presentation/vetterl. (Landing page only in one note; full PDF read in another.)

Abstract-only or landing-page-only, so no findings cited: K. Brew and E. Ahene, "Threat Landscape Across Multiple Cloud Service Providers Using Honeypots as an Attack Source," in *Frontiers in Cyber Security*, Springer, 2022, pp. 163-179, doi: 10.1007/978-981-19-8445-7_11 (https://www.researchgate.net/publication/365987525_Threat_Landscape_Across_Multiple_Cloud_Service_Providers_Using_Honeypots_as_an_Attack_Source); K. Sunada and N. Torii, CSS2021 Proceedings, pp. 71-78, IPSJ, Oct. 2021 (https://ipsj.ixsq.nii.ac.jp/records/214409/export/bibtex); J. Smith, "The Flavor of Clouds," SANS Institute, Feb. 17, 2025 (https://www.sans.edu/cyber-research/flavor-clouds-some-cloud-platforms-more-attractive-attackers).
