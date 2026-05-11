import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../AuthContext.jsx';
import ErrorMessage from '../components/ErrorMessage.jsx';

export default function RegisterPage() {
  const navigate = useNavigate();
  const { register, login } = useAuth();
  const [form, setForm] = useState({ username: '', email: '', password: '' });
  const [error, setError] = useState('');

  function updateField(event) {
    setForm((current) => ({ ...current, [event.target.name]: event.target.value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    try {
      await register(form);
      await login({ login: form.username, password: form.password });
      navigate('/profile');
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <main className="page narrow-page">
      <section className="page-heading">
        <div>
          <p className="eyebrow">Аккаунт</p>
          <h1>Регистрация</h1>
        </div>
      </section>
      <form className="form-panel" onSubmit={handleSubmit}>
        <ErrorMessage message={error} />
        <label>
          Имя пользователя
          <input name="username" value={form.username} onChange={updateField} required minLength="3" />
        </label>
        <label>
          Email
          <input name="email" type="email" value={form.email} onChange={updateField} required />
        </label>
        <label>
          Пароль
          <input name="password" type="password" value={form.password} onChange={updateField} required minLength="6" />
        </label>
        <button className="button" type="submit">Создать аккаунт</button>
        <p className="form-note">Уже есть аккаунт? <Link to="/login">Войдите</Link></p>
      </form>
    </main>
  );
}
