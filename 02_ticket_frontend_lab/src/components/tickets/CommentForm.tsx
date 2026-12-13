import { useState } from "react";
import type { CommentCreatePayload, UserRead } from "../../types/ticket";

interface CommentFormProps {
  users: UserRead[];
  onSubmitComment: (payload: CommentCreatePayload) => Promise<void>;
}

export function CommentForm({ users, onSubmitComment }: CommentFormProps) {
  const [authorId, setAuthorId] = useState<string>(
    users[2] ? String(users[2].id) : users[0] ? String(users[0].id) : "1"
  );
  const [body, setBody] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const cleaned = body.trim();
    if (!cleaned) {
      setError("Comment text cannot be empty.");
      return;
    }
    setError(null);
    setSubmitting(true);
    try {
      await onSubmitComment({
        author_id: Number(authorId) || 1,
        body: cleaned,
      });
      setBody("");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to submit comment."
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="comment-form" noValidate>
      <div className="field">
        <label htmlFor="comment-author">Comment Author</label>
        <select
          id="comment-author"
          value={authorId}
          onChange={(e) => setAuthorId(e.target.value)}
        >
          {users.length === 0 && <option value="1">Default User #1</option>}
          {users.map((u) => (
            <option key={u.id} value={u.id}>
              {u.name} ({u.role})
            </option>
          ))}
        </select>
      </div>

      <div className="field">
        <label htmlFor="comment-body">Add Comment *</label>
        <textarea
          id="comment-body"
          rows={3}
          value={body}
          onChange={(e) => setBody(e.target.value)}
          placeholder="Write progress notes or resolution update..."
          aria-invalid={Boolean(error)}
          aria-describedby={error ? "comment-error" : undefined}
        />
        {error && (
          <p id="comment-error" className="field-error" role="alert">
            {error}
          </p>
        )}
      </div>

      <button type="submit" className="btn btn-secondary" disabled={submitting}>
        {submitting ? "Posting..." : "Post Comment"}
      </button>
    </form>
  );
}
