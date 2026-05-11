import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { apiFetch, toQuery } from '../api.js';
import ErrorMessage from '../components/ErrorMessage.jsx';
import VideoCard from '../components/VideoCard.jsx';

export default function CategoriesPage() {
  const [categories, setCategories] = useState([]);
  const [activeId, setActiveId] = useState('');
  const [videos, setVideos] = useState([]);
  const [error, setError] = useState('');

  async function loadCategories() {
    try {
      const data = await apiFetch('/categories');
      setCategories(data);
      if (data[0]) {
        setActiveId(String(data[0].id));
      }
    } catch (err) {
      setError(err.message);
    }
  }

  async function loadVideos(categoryId) {
    if (!categoryId) return;
    try {
      setVideos(await apiFetch(`/videos${toQuery({ category_id: categoryId })}`));
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    loadCategories();
  }, []);

  useEffect(() => {
    loadVideos(activeId);
  }, [activeId]);

  return (
    <main className="page">
      <section className="page-heading">
        <div>
          <p className="eyebrow">Навигация</p>
          <h1>Категории</h1>
        </div>
        <Link className="button button-ghost" to="/">К общему списку</Link>
      </section>

      <ErrorMessage message={error} />

      <div className="category-tabs">
        {categories.map((category) => (
          <button
            key={category.id}
            className={String(category.id) === activeId ? 'tab active' : 'tab'}
            onClick={() => setActiveId(String(category.id))}
          >
            {category.name}
          </button>
        ))}
      </div>

      {videos.length ? (
        <section className="video-grid">
          {videos.map((video) => <VideoCard key={video.id} video={video} />)}
        </section>
      ) : (
        <div className="empty-state">В этой категории пока нет видео.</div>
      )}
    </main>
  );
}
