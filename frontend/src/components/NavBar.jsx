import { NavLink } from 'react-router-dom'

export default function NavBar({ technician, onLogout }) {
  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <span className="navbar-logo">⚙</span>
        <span className="navbar-title">HackHire</span>
      </div>
      <div className="navbar-links">
        <NavLink to="/" end className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
          Tournée
        </NavLink>
        <NavLink to="/anomalies" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
          Anomalies
        </NavLink>
      </div>
      <div className="navbar-user">
        <span className="navbar-tech-name">{technician?.name || technician?.matricule}</span>
        <button className="btn-logout" onClick={onLogout}>Déconnexion</button>
      </div>
    </nav>
  )
}
