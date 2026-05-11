import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { apiFetch } from '../api.js';
import ErrorMessage from '../components/ErrorMessage.jsx';

export default function UploadPage() {
  const navigate = useNavigate();
  const [categories, setCategories] = useState([]);
  const [form, setForm] = useState({ title: '', description: '', category_id: '' });
  const [videoFile, setVideoFile] = useState(null);
  const [coverFile, setCoverFile] = useState(null);
  const [status, setStatus] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    apiFetch('/categories').then(setCategories).catch(() => setCategories([]));
  }, []);

  function updateField(event) {
    setForm((current) => ({ ...current, [event.target.name]: event.target.value }));
  }

  async function uploadFile(videoId, type, file) {
    const body = new FormData();
    body.append('file', file);
    return apiFetch(`/videos/${videoId}/${type}`, {
      method: 'POST',
      body
    });
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    setStatus('Создаём карточку видео...');

    try {
      if (!videoFile) {
        throw new Error('Выберите .mp4 файл');
      }

      const video = await apiFetch('/videos', {
        method: 'POST',
        body: JSON.stringify({
          title: form.title,
          description: form.description,
          category_id: form.category_id ? Number(form.category_id) : null
        })
      });

      setStatus('Загружаем видеофайл...');
      await uploadFile(video.id, 'upload', videoFile);

      if (coverFile) {
        setStatus('Загружаем обложку...');
        await uploadFile(video.id, 'cover', coverFile);
      }

      setStatus('Готово');
      navigate(`/videos/${video.id}`);
    } catch (err) {
      setStatus('');
      setError(err.message);
    }
  }

  return (
    <main className="page narrow-page">
      <section className="page-heading">
        <div>
          <p className="eyebrow">Публикация</p>
          <h1>Загрузить видео</h1>
        </div>
      </section>

      <form className="form-panel" onSubmit={handleSubmit}>
        <ErrorMessage message={error} />
        {status && <div className="alert">{status}</div>}

        <label>
          Название
          <input name="title" value={form.title} onChange={updateField} required minLength="3" />
        </label>

        <label>
          Описание
          <textarea name="description" value={form.description} onChange={updateField} rows="5" />
        </label>

        <label>
          Категория
          <select name="category_id" value={form.category_id} onChange={updateField}>
            <option value="">Без категории</option>
            {categories.map((category) => (
              <option key={category.id} value={category.id}>{category.name}</option>
            ))}
          </select>
        </label>

        <label>
          Видео .mp4
          <input
            type="file"
            accept="video/mp4,.mp4"
            onChange={(event) => setVideoFile(event.target.files[0])}
            required
          />
        </label>

        <label>
          Обложка
          <input
            type="file"
            accept="image/jpeg,image/png,image/webp"
            onChange={(event) => setCoverFile(event.target.files[0])}
          />
        </label>

        <button className="button" type="submit">Опубликовать</button>
      </form>
    </main>
  );
}
