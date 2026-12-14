# Contexte
La cellule anto-fraude d'une banque en ligne a cloturé 6 comptes de "mules" ouvers par des étudiants majeurs. Tous disent avoir été recrutés par le meme compte Snapchat "kash_nomade":

> kash_nomade: Snapchat
> "Gagner 300 euro par semaine depuis ton tel, je t'explique en privé."

Ils ont prété leur compte pour faire transiter des virements.

> La banque vous demande de recenser les comptes et identifiants du recuteur, et ce que ses photos révèlent de son mode opératoire.

# Analyse

```Bash
(base) ╭─ 👨‍💼 felixmarquet at 💻 MacBook-Pro-de-Felix in 📁 ~
╰─λ maigret kash_nomade          
[+] MAIGRET 0.6.7 - collect a dossier by username from thousands of sites
[♥] Support Maigret — sites database & development
[♥] Donate on Patreon: https://www.patreon.com/soxoj
[+] Using sites database: /Users/felixmarquet/.maigret/data.json (28207 sites)
[-] Starting a search on top 510 sites from the Maigret database...
[!] You can run search by full list of sites with flag `-a`
[*] Checking username kash_nomade on:
Searching |█▍                                      | ▇▅▃ 17/510 [3%] in 1s (~48s, 13.5/s) [executors.py:72] ERROR  14:51:59 Error in worker: ' getUser(username'
Traceback (most recent call last):
  File "/Users/felixmarquet/Library/Application Support/pipx/venvs/maigret/lib/python3.15/site-packages/maigret/executors.py", line 55, in worker
    result = query_task.result()
  File "/Users/felixmarquet/Library/Application Support/pipx/venvs/maigret/lib/python3.15/site-packages/maigret/checking.py", line 1125, in check_site_for_username
    default_result = make_site_result(
        site, username, options, logger, retry=kwargs.get('retry'), keywords=keywords
    )
  File "/Users/felixmarquet/Library/Application Support/pipx/venvs/maigret/lib/python3.15/site-packages/maigret/checking.py", line 1091, in make_site_result
    payload = format_payload(site.request_payload, username)
  File "/Users/felixmarquet/Library/Application Support/pipx/venvs/maigret/lib/python3.15/site-packages/maigret/checking.py", line 937, in format_payload
    return {k: format_payload(v, username) for k, v in value.items()}
               ~~~~~~~~~~~~~~^^^^^^^^^^^^^
  File "/Users/felixmarquet/Library/Application Support/pipx/venvs/maigret/lib/python3.15/site-packages/maigret/checking.py", line 935, in format_payload
    return value.format(username=username)
           ~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^
KeyError: ' getUser(username'
Searching |███████▉                                | ▃▁▃ 101/510 [20%] in 4s (~16s, 26.3/s) [executors.py:72] ERROR  14:52:02 Error in worker: ' matchedUser(username'
Traceback (most recent call last):
  File "/Users/felixmarquet/Library/Application Support/pipx/venvs/maigret/lib/python3.15/site-packages/maigret/executors.py", line 55, in worker
    result = query_task.result()
  File "/Users/felixmarquet/Library/Application Support/pipx/venvs/maigret/lib/python3.15/site-packages/maigret/checking.py", line 1125, in check_site_for_username
    default_result = make_site_result(
        site, username, options, logger, retry=kwargs.get('retry'), keywords=keywords
    )
  File "/Users/felixmarquet/Library/Application Support/pipx/venvs/maigret/lib/python3.15/site-packages/maigret/checking.py", line 1091, in make_site_result
    payload = format_payload(site.request_payload, username)
  File "/Users/felixmarquet/Library/Application Support/pipx/venvs/maigret/lib/python3.15/site-packages/maigret/checking.py", line 937, in format_payload
    return {k: format_payload(v, username) for k, v in value.items()}
               ~~~~~~~~~~~~~~^^^^^^^^^^^^^
  File "/Users/felixmarquet/Library/Application Support/pipx/venvs/maigret/lib/python3.15/site-packages/maigret/checking.py", line 935, in format_payload
    return value.format(username=username)
           ~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^
KeyError: ' matchedUser(username'
[+] Twitter: https://twitter.com/kash_nomade
 ├─uid: VXNlcjoyMTE1MzgwOTA4NjYwMzEwMDE2
 ├─fullname: kash nomade
 ├─bio: Je bosse depuis mon tel. Compte fictif de formation.
 ├─created_at: 2026-10-28 09:52:34+00:00
 ├─image: https://pbs.twimg.com/profile_images/2115385787701211136/nhKybVyn.jpg
 ├─image_bg: https://pbs.twimg.com/profile_banners/2115380908660310016/1793182327
 ├─is_protected: False
 ├─follower_count: 0
 ├─following_count: 16
 └─favourites_count: 7
[+] Memrise: https://www.memrise.com/user/kash_nomade/
[+] Snapchat: https://www.snapchat.com/add/kash_nomade
Searching |████████████████████████████████████████| 510/510 [100%] in 34.6s (14.78/s) 
[!] Too many errors of type "Bot protection" (7.25%). Try to switch to another ip address
[!] Too many errors of type "Access denied" (6.86%). It's recommended to use --cloudflare-bypass or a proxy, e.g. https://www.rapidproxy.io/?ref=soxoj
[-] You can see detailed site check errors with a flag `--print-errors`
[-] Extracted IDs: {}
[*] Short text report:
Search by username kash_nomade returned 3 accounts.
Extended info extracted from 1 accounts.
Interests (tags): messaging, social, apps, education
```

https://x.com/kash_nomade
https://www.snapchat.com/@kash_nomade
https://linktr.ee/kashnomade
https://fr.pinterest.com/kashnomade/

