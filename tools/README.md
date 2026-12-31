# Adding a post

Run from the repo root:

    python3 tools/add_post.py drafts/my-post.txt --slug my-post-slug --excerpt "One or two sentences."

Draft format (plain text):

    Post title on the first line

    Key takeaways

    - Takeaway one
    - Takeaway two

    Opening paragraph.

    A question that becomes a main heading?

    Paragraph text.

    A short line with no period becomes a subheading

    More text.

    Link words with [free consultation](https://paperbell.me/knownandloved). Bare web addresses also become clickable.

    FAQ: A heading that fits this post, such as Questions about money and control

    A question?

    Its answer.

The script checks for em dashes and directive wording ("you should", "you must", "you need to", "you have to"), builds the page with a header image and FAQ structured data, and updates the blog index, homepage cards, sitemap, llms.txt and counts. Merging the pull request publishes the post.
