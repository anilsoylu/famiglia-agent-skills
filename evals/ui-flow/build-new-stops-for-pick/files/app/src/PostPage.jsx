const post = {
  title: "Why we moved our queue to Postgres",
  author: "Dana Reyes",
  url: "https://blog.example/posts/queue-on-postgres",
  body: "For three years our jobs ran on Redis. This is how and why we moved them to Postgres, and what we'd do differently.",
};

export function PostPage() {
  return (
    <article className="post">
      <header className="post-header">
        <h1>{post.title}</h1>
        <p className="byline">by {post.author}</p>
        <button className="share-button" type="button">Share</button>
      </header>
      <p>{post.body}</p>
    </article>
  );
}
