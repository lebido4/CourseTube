import { useEffect, useState } from 'react';
import { apiFetch } from '../api.js';
import ErrorMessage from '../components/ErrorMessage.jsx';
import VideoCard from '../components/VideoCard.jsx';

export default function AdminPage() {
  const [users, setUsers] = useState([]);
  const [comments, setComments] = useState([]);
  const [videos, setVideos] = useState([]);
  const [categoryName, setCategoryName] = useState('');
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');

  async function loadAll() {
    setError('');
    try {
      const [usersData, commentsData, videosData] = await Promise.all([
        apiFetch('/users'),
        apiFetch('/comments'),
        apiFetch('/videos')
      ]);
      setUsers(usersData);
      setComments(commentsData);
      setVideos(videosData);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    loadAll();
  }, []);

  async function updateRole(userId, role) {
    try {
      const updated = await apiFetch(`/users/${userId}/role`, {
        method: 'PATCH',
        body: JSON.stringify({ role })
      });
      setUsers((current) => current.map((user) => (user.id === userId ? updated : user)));
    } catch (err) {
      setError(err.message);
    }
  }

  async function deleteUser(userId) {
    try {
      await apiFetch(`/users/${userId}`, { method: 'DELETE' });
      setUsers((current) => current.filter((user) => user.id !== userId));
    } catch (err) {
      setError(err.message);
    }
  }

  async function moderateComment(commentId, isHidden) {
    try {
      const updated = await apiFetch(`/comments/${commentId}/moderate`, {
        method: 'PATCH',
        body: JSON.stringify({ is_hidden: isHidden })
      });
      setComments((current) => current.map((comment) => (comment.id === commentId ? updated : comment)));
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

  async function deleteVideo(videoId) {
    try {
      await apiFetch(`/videos/${videoId}`, { method: 'DELETE' });
      setVideos((current) => current.filter((video) => video.id !== videoId));
    } catch (err) {
      setError(err.message);
    }
  }

  async function createCategory(event) {
    event.preventDefault();
    setMessage('');
    try {
      await apiFetch('/categories', {
        method: 'POST',
        body: JSON.stringify({ name: categoryName })
      });
      setCategoryName('');
      setMessage('Категория создана');
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <main className="page">
      <section className="page-heading">
        <div>
          <p className="eyebrow">Модерация</p>
          <h1>Админ-панель</h1>
        </div>
      </section>

      <ErrorMessage message={error} />
      {message && <div className="alert">{message}</div>}

      <section className="admin-grid">
        <div className="admin-panel">
          <h2>Пользователи</h2>
          <div className="table-list">
            {users.map((user) => (
              <div className="table-row" key={user.id}>
                <div>
                  <strong>{user.username}</strong>
                  <span>{user.email}</span>
                </div>
                <select value={user.role} onChange={(event) => updateRole(user.id, event.target.value)}>
                  <option value="user">user</option>
                  <option value="admin">admin</option>
                </select>
                <button className="button button-danger button-small" onClick={() => deleteUser(user.id)}>
                  Удалить
                </button>
              </div>
            ))}
          </div>
        </div>

        <div className="admin-panel">
          <h2>Категории</h2>
          <form className="inline-form" onSubmit={createCategory}>
            <input value={categoryName} onChange={(event) => setCategoryName(event.target.value)} placeholder="Новая категория" />
            <button className="button" type="submit">Добавить</button>
          </form>
        </div>
      </section>

      <section className="admin-panel full-width-panel">
        <h2>Комментарии</h2>
        <div className="comment-list">
          {comments.map((comment) => (
            <article className={comment.is_hidden ? 'comment hidden-comment' : 'comment'} key={comment.id}>
              <div className="meta-row">
                <strong>{comment.username}</strong>
                <span>video #{comment.video_id}</span>
              </div>
              <p>{comment.text}</p>
              <div className="row-actions">
                <button className="button button-small" onClick={() => moderateComment(comment.id, !comment.is_hidden)}>
                  {comment.is_hidden ? 'Показать' : 'Скрыть'}
                </button>
                <button className="button button-danger button-small" onClick={() => deleteComment(comment.id)}>
                  Удалить
                </button>
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="admin-panel full-width-panel">
        <h2>Видео</h2>
        {videos.length ? (
          <section className="video-grid">
            {videos.map((video) => <VideoCard key={video.id} video={video} onDelete={deleteVideo} />)}
          </section>
        ) : (
          <div className="empty-state">Видео пока нет.</div>
        )}
      </section>
    </main>
  );
}
