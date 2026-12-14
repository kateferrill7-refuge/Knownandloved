HOW TO PUT THIS SITE LIVE ON GITHUB PAGES

1. Open your website's repository on github.com.
2. Click Add file > Upload files, then drag in everything inside this folder (not the folder itself):
   index.html, 404.html, faq/, blog/, refund-policy/, assets/, robots.txt, sitemap.xml, llms.txt
   Keep the folders as they are. Do NOT delete or replace the existing CNAME file in the repo.
   Commit the changes to the branch Pages publishes from (usually main).
3. Wait a minute or two, then open these to check: /faq/, /refund-policy/, /blog/, /sitemap.xml
4. In Google Search Console, submit https://www.knownlovedcoaching.com/sitemap.xml
5. HeyCatch analytics is installed on every page. Open the live site in a normal browser, click around,
   then press "I've installed" in your HeyCatch dashboard.

Note: GitHub Pages cannot do redirect rules, so HeyCatch short links (like /x) may not work.
