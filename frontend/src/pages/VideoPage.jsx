import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { useAuth } from '../AuthContext.jsx';
import { apiFetch } from '../api.js';
import ErrorMessage from '../components/ErrorMessage.jsx';

export default function VideoPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const [video, setVideo] = useState(null);
  const [comments, setComments] = useState([]);
  const [likes, setLikes] = useState({ likes_count: 0, liked_by_me: false });
  const [commentText, setCommentText] = useState('');
  const [error, setError] = useState('');

  async function loadPage() {
    setError('');
    try {
      const [videoData, commentsData, likesData] = await Promise.all([
        apiFetch(`/videos/${id}`),
        apiFetch(`/videos/${id}/comments`),
        apiFetch(`/videos/${id}/likes`)
      ]);
      setVideo(videoData);
      setComments(commentsData);
      setLikes(likesData);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    loadPage();
  }, [id]);

  async function toggleLike() {
    try {
      const method = likes.liked_by_me ? 'DELETE' : 'POST';
      setLikes(await apiFetch(`/videos/${id}/like`, { method }));
    } catch (err) {
      setError(err.message);
    }
  }

  async function addComment(event) {
    event.preventDefault();
    if (!commentText.trim()) return;
    try {
      const newComment = await apiFetch(`/videos/${id}/comments`, {
        method: 'POST',
        body: JSON.stringify({ text: commentText })
      });
      setComments((current) => [...current, newComment]);
      setCommentText('');
    } catch (err) {
      setError(err.message);
    }
  }

  async function deleteComment(commentId) {
    try {
      await apiFetch(`/comments/${commentId}`, { method: 'DELETE' });
      setComments((current) => current.filter((comment) => comment.id !== commentId));
    } catch (err) {
      setError(err.message);
    }
  }

  if (!video && !error) {
    return <main className="page"><div className="empty-state">Загрузка...</div></main>;
  }

  return (
    <main className="page">
      <ErrorMessage message={error} />
      {video && (
        <>
          <section className="watch-layout">
            <div className="player-wrap">
              {video.video_url ? (
                <video className="player" controls poster={video.cover_url || undefined} src={video.video_url} />
              ) : (
                <div className="empty-player">Файл видео ещё не загружен.</div>
              )}
            </div>
            <aside className="watch-panel">
              <p className="eyebrow">{video.category?.name || 'Без категории'}</p>
              <h1>{video.title}</h1>
              <p>{video.description || 'Описание не добавлено.'}</p>
              <div className="meta-row">
                <span>{video.views_count} просмотров</span>
                <span>ID автора: {video.owner_id}</span>
              </div>
              {user ? (
                <button className="button" onClick={toggleLike}>
                  {likes.liked_by_me ? 'Убрать лайк' : 'Поставить лайк'} · {likes.likes_count}
                </button>
              ) : (
                <Link className="button button-ghost" to="/login">Войдите, чтобы поставить лайк</Link>
              )}
            </aside>
          </section>

          <section className="comments-section">
            <h2>Комментарии</h2>
            {user ? (
              <form className="comment-form" onSubmit={addComment}>
                <textarea
                  value={commentText}
                  onChange={(event) => setCommentText(event.target.value)}
                  placeholder="Напишите комментарий"
                />
                <button className="button" type="submit">Отправить</button>
              </form>
            ) : (
              <div className="empty-state">Комментарии могут оставлять только авторизованные пользователи.</div>
            )}

            <div className="comment-list">
              {comments.length ? comments.map((comment) => (
                <article className={comment.is_hidden ? 'comment hidden-comment' : 'comment'} key={comment.id}>
                  <div className="meta-row">
                    <strong>{comment.username}</strong>
                    <span>{new Date(comment.created_at).toLocaleString()}</span>
                  </div>
                  <p>{comment.text}</p>
                  {(user?.role === 'admin' || user?.id === comment.user_id) && (
                    <button className="button button-danger button-small" onClick={() => deleteComment(comment.id)}>
                      Удалить
                    </button>
                  )}
                </article>
              )) : <div className="empty-state">Комментариев пока нет.</div>}
            </div>
          </section>
        </>
      )}
    </main>
  );
}
