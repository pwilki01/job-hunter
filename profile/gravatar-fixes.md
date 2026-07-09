# Gravatar Setup — copy/paste checklist

Gravatar has no API we can call without your account password, so this is a
~5-minute manual update. Use **pwilki01@gmail.com** — it must match the email
GitHub uses if you want the avatar to sync there.

Photo to upload: `C:\Users\pwilk\OneDrive\Resumes\profile-pic-github.jpg`

---

## 1. Sign in / create account (2 min)

1. Go to **https://gravatar.com** (or https://gravatar.com/connect)
2. Sign in with **pwilki01@gmail.com** (WordPress.com / Google / email — same
   mailbox GitHub associates with your account)
3. If new: verify the email

## 2. Profile photo (1 min)

1. **Profile** → **Avatar** (or **Manage Gravatars** → upload)
2. Upload `profile-pic-github.jpg` from the path above
3. Crop square, face centered (same headshot as GitHub README / website)
4. Set rating: **G** (professional; required for most sites)

## 3. Profile details — paste these

Open **Profile** → **Edit Profile** (or https://gravatar.com/profile).

| Field | Paste |
|---|---|
| **Display name** | Phillip Wilkins |
| **Location** | Louisville, KY |
| **Job title** | AI Solutions Engineer |
| **Company** | Independent Consultant |
| **Bio / About** | See block below |

**Bio — PASTE:**

> AI Solutions Engineer with 15+ years building production GenAI systems for
> Microsoft and enterprise customers — RAG applications, AI agents, LLM APIs,
> and the data platforms underneath them. Azure OpenAI, AI Foundry, AI Search,
> Semantic Kernel, Python/FastAPI, React. Certified: Azure AI Engineer (AI-102),
> Azure Data Scientist (DP-100), Azure Data Engineer (DP-203).

## 4. Links — add all three

In **Profile** → **Links** (or Contact Info / URLs):

| Label | URL |
|---|---|
| Website | https://phillipwilkins.azurewebsites.net |
| LinkedIn | https://www.linkedin.com/in/phillipwilkins/ |
| GitHub | https://github.com/pwilki01 |

## 5. Sync with GitHub (1 min)

GitHub only uses Gravatar when you **remove** a custom uploaded avatar:

1. **https://github.com/settings/profile**
2. If you have a custom photo → remove it
3. Within a few minutes GitHub should show your Gravatar image

If GitHub still shows the old photo: hard-refresh or wait ~15 min for CDN cache.

To keep GitHub’s custom upload *and* Gravatar elsewhere: skip step 5 — Gravatar
still helps on Stack Overflow, WordPress, forums, and any site that uses the
Gravatar service by email hash.

## Alignment checklist

After saving, these should match:

| | Gravatar | GitHub README | Website | LinkedIn (manual) |
|---|---|---|---|---|
| Name | Phillip Wilkins | Phillip Wilkins | Phillip Wilkins | Phillip Wilkins |
| Title | AI Solutions Engineer | AI Solutions Engineer | AI Solutions Engineer | Freelance AI Consultant |
| Location | Louisville, KY | Louisville, KY | La Grange, KY | Louisville metro |
| Photo | profile-pic-github.jpg | profile.jpg (same) | phillip-wilkins.jpg | same headshot |
| Site | phillipwilkins.azurewebsites.net | ✓ | ✓ | ✓ |

## Optional: second email

If you use another email publicly, add it under Gravatar → **Emails** and
upload the same avatar to that address too (same image, both get the hash).
