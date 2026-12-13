import type { CommentRead } from "../../types/ticket";

interface CommentListProps {
  comments: CommentRead[];
}

export function CommentList({ comments }: CommentListProps) {
  if (comments.length === 0) {
    return (
      <p className="muted">No comments yet. Add the first update below.</p>
    );
  }

  return (
    <ul className="comment-list">
      {comments.map((comment) => (
        <li key={comment.id} className="comment-item">
          <div className="comment-header">
            <strong>
              {comment.author?.name ?? `User #${comment.author_id}`}
            </strong>
            <span className="comment-meta">
              {comment.author?.role ?? "member"} •{" "}
              {new Date(comment.created_at).toLocaleString()}
            </span>
          </div>
          <p className="comment-body">{comment.body}</p>
        </li>
      ))}
    </ul>
  );
}
