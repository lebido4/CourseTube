import { useEffect, useState } from 'react';
import { apiFetch, toQuery } from '../api.js';
import ErrorMessage from '../components/ErrorMessage.jsx';
import VideoCard from '../components/VideoCard.jsx';

export default function HomePage() {
  const [videos, setVideos] = useState([]);
  const [categories, setCategories] = useState([]);
  const [search, setSearch] = useState('');
  const [categoryId, setCategoryId] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  async function loadVideos(params = {}) {
    setLoading(true);
    setError('');
    try {
      const data = await apiFetch(`/videos${toQuery(params)}`);
      setVideos(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function loadCategories() {
    try {
      setCategories(await apiFetch('/categories'));
    } catch {
      setCategories([]);
    }
  }

  useEffect(() => {
    loadCategories();
    loadVideos();
  }, []);

  function handleSubmit(event) {
    event.preventDefault();
    loadVideos({ search, category_id: categoryId });
  }

  return (
    <main className="page">
      <section className="page-heading">
        <div>
          <p className="eyebrow">Учебный видеохостинг</p>
          <h1>Видео</h1>
        </div>
      </section>

      <form className="toolbar" onSubmit={handleSubmit}>
        <input
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder="Поиск по названию или описанию"
        />
        <select value={categoryId} onChange={(event) => setCategoryId(event.target.value)}>
          <option value="">Все категории</option>
          {categories.map((category) => (
            <option key={category.id} value={category.id}>{category.name}</option>
          ))}
        </select>
        <button className="button" type="submit">Найти</button>
      </form>

      <ErrorMessage message={error} />

      {loading ? (
        <div className="empty-state">Загрузка видео...</div>
      ) : videos.length ? (
        <section className="video-grid">
          {videos.map((video) => <VideoCard key={video.id} video={video} />)}
        </section>
      ) : (
        <div className="empty-state">Видео пока не добавлены.</div>
      )}
    </main>
  );
}
