# Trending News পরিচালনা

## প্রকাশিত সাইট

- Global: https://convincingalamin.github.io/pulsewire-news/
- বাংলা: https://convincingalamin.github.io/pulsewire-news/bn/
- Admin: https://convincingalamin.github.io/pulsewire-news/admin/

## পোস্ট সম্পাদনা

Admin থেকে শুধু এই repository-র জন্য Contents: Read and write অনুমতিসহ
একটি মেয়াদযুক্ত GitHub fine-grained token ব্যবহার করা যায়। Token কাউকে পাঠাবেন না।
এটি ট্যাবের মেমরিতে থাকে এবং সরাসরি GitHub API-তে যায়। ট্যাব বন্ধ করলে বা
সংযোগ বিচ্ছিন্ন করলে মুছে যায়। বিকল্পভাবে GitHub-এর নিজস্ব লগইন দিয়ে
`content/posts` ফোল্ডারের JSON ফাইল সম্পাদনা করা যায়।

Draft ফাইলও public repository-তে পড়া যায়। গোপন তথ্য রাখবেন না।
Published পোস্টের জন্য অন্তত একটি ভাষায় title ও body দিন। Commit হলে
GitHub Actions সাইট পুনরায় তৈরি করে।

## অটো সিঙ্ক

প্রতি তিন ঘণ্টায় GitHub Actions Google Trends-এর US, GB, IN ও BD ফিড থেকে
সংযুক্ত সূত্রসহ সংক্ষিপ্ত পোস্ট তৈরি করে। USGS-এর ভূমিকম্পের তথ্য থেকেও
সংক্ষিপ্ত রিপোর্ট তৈরি হয়। পুরোনো সম্পাদিত পোস্ট সাধারণত অপরিবর্তিত থাকে।
Actions-এর Publish Trending News থেকে Run workflow দিয়েও চালানো যায়।
ফিডের প্রাপ্যতা ও GitHub-এর scheduling অনুযায়ী সময় বদলাতে পারে।

ঐচ্ছিক AI লেখার জন্য repository Settings → Secrets and variables → Actions-এ
`AI_API_KEY` secret এবং `AI_ENDPOINT`, `AI_MODEL` variables সেট করুন।
Endpoint হবে HTTPS OpenAI-compatible chat completions URL। AI সেবার খরচ
হতে পারে। কনফিগার না করলে সূত্রসহ সাধারণ সংক্ষিপ্তসার তৈরি হয়।

সম্পূর্ণ সংবাদ বা ছবি অন্য সাইট থেকে কপি করা হয় না। ছবি যোগ করলে ব্যবহারের
অনুমতি, ক্রেডিট ও লাইসেন্স নিশ্চিত করুন। AI লেখা প্রকাশের আগে যাচাই করুন।

## স্থানীয় বিল্ড

Python 3.10 বা পরের সংস্করণে `python newsroom.py` এবং `python build_site.py`
চালান। ফলাফল `_site` ফোল্ডারে তৈরি হবে।
