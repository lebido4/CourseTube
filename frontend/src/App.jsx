import { Link, NavLink, Route, Routes } from 'react-router-dom';
import { useAuth } from './AuthContext.jsx';
import AdminPage from './pages/AdminPage.jsx';
import CategoriesPage from './pages/CategoriesPage.jsx';
import HomePage from './pages/HomePage.jsx';
import LoginPage from './pages/LoginPage.jsx';
import ProfilePage from './pages/ProfilePage.jsx';
import RegisterPage from './pages/RegisterPage.jsx';
import UploadPage from './pages/UploadPage.jsx';
import VideoPage from './pages/VideoPage.jsx';
import ProtectedRoute from './components/ProtectedRoute.jsx';

function Layout() {
  const { user, isAdmin, logout } = useAuth();

  return (
    <>
      <header className="topbar">
        <Link className="brand" to="/">CourseTube</Link>
        <nav className="nav">
          <NavLink to="/">Видео</NavLink>
          <NavLink to="/categories">Категории</NavLink>
          {user && <NavLink to="/upload">Загрузка</NavLink>}
          {user && <NavLink to="/profile">Профиль</NavLink>}
          {isAdmin && <NavLink to="/admin">Админ</NavLink>}
        </nav>
        <div className="auth-actions">
          {user ? (
            <>
              <span className="user-badge">{user.username}</span>
              <button className="button button-ghost" onClick={logout}>Выйти</button>
            </>
          ) : (
            <>
              <Link className="button button-ghost" to="/login">Войти</Link>
              <Link className="button" to="/register">Регистрация</Link>
            </>
          )}
        </div>
      </header>

      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/videos/:id" element={<VideoPage />} />
        <Route path="/categories" element={<CategoriesPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route
          path="/upload"
          element={
            <ProtectedRoute>
              <UploadPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/profile"
          element={
            <ProtectedRoute>
              <ProfilePage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin"
          element={
            <ProtectedRoute adminOnly>
              <AdminPage />
            </ProtectedRoute>
          }
        />
      </Routes>
    </>
  );
}

export default function App() {
  return <Layout />;
}
