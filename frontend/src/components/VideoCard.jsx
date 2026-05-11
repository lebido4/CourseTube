import { Link } from 'react-router-dom';

export default function VideoCard({ video, onDelete }) {
  return (
    <article className="video-card">
      <Link to={`/videos/${video.id}`} className="thumb-link">
        {video.cover_url ? (
          <img src={video.cover_url} alt={video.title} className="thumb-image" />
        ) : (
          <div className="thumb-placeholder">MP4</div>
        )}
      </Link>
      <div className="video-card-body">
        <Link to={`/videos/${video.id}`} className="video-title">
          {video.title}
        </Link>
        <p>{video.description || 'Описание не добавлено.'}</p>
        <div className="meta-row">
          <span>{video.category?.name || 'Без категории'}</span>
          <span>{video.views_count} просмотров</span>
        </div>
        {onDelete && (
          <button className="button button-danger button-small" onClick={() => onDelete(video.id)}>
            Удалить
          </button>
        )}
      </div>
    </article>
  );
}
