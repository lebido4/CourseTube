import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../AuthContext.jsx';
import ErrorMessage from '../components/ErrorMessage.jsx';

export default function LoginPage() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [form, setForm] = useState({ login: '', password: '' });
  const [error, setError] = useState('');

  function updateField(event) {
    setForm((current) => ({ ...current, [event.target.name]: event.target.value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    try {
      await login(form);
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
          <h1>Вход</h1>
        </div>
      </section>
      <form className="form-panel" onSubmit={handleSubmit}>
        <ErrorMessage message={error} />
        <label>
          Логин или email
          <input name="login" value={form.login} onChange={updateField} required />
        </label>
        <label>
          Пароль
          <input name="password" type="password" value={form.password} onChange={updateField} required />
        </label>
        <button className="button" type="submit">Войти</button>
        <p className="form-note">Нет аккаунта? <Link to="/register">Зарегистрируйтесь</Link></p>
      </form>
    </main>
  );
}
