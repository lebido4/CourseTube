import { useEffect, useState } from 'react';
import { useAuth } from '../AuthContext.jsx';
import { apiFetch, toQuery } from '../api.js';
import ErrorMessage from '../components/ErrorMessage.jsx';
import VideoCard from '../components/VideoCard.jsx';

export default function ProfilePage() {
  const { user } = useAuth();
  const [videos, setVideos] = useState([]);
  const [error, setError] = useState('');

  async function loadVideos() {
    if (!user) return;
    try {
      setVideos(await apiFetch(`/videos${toQuery({ owner_id: user.id })}`));
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    loadVideos();
  }, [user?.id]);

  async function deleteVideo(videoId) {
    try {
      await apiFetch(`/videos/${videoId}`, { method: 'DELETE' });
      setVideos((current) => current.filter((video) => video.id !== videoId));
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <main className="page">
      <section className="page-heading profile-heading">
        <div>
          <p className="eyebrow">Личный кабинет</p>
          <h1>{user.username}</h1>
          <p>{user.email} · роль: {user.role}</p>
        </div>
      </section>

      <ErrorMessage message={error} />

      <h2>Мои видео</h2>
      {videos.length ? (
        <section className="video-grid">
          {videos.map((video) => <VideoCard key={video.id} video={video} onDelete={deleteVideo} />)}
        </section>
      ) : (
        <div className="empty-state">Вы ещё не загрузили видео.</div>
      )}
    </main>
  );
}
