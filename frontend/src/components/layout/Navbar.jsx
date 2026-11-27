import { useState } from "react";
import { NavLink, Link } from "react-router-dom";
import { Activity, Menu, X } from "lucide-react";

function Navbar() {
    const [menuOpen, setMenuOpen] = useState(false);

    function closeMenu() {
        setMenuOpen(false);
    }

    function getNavLinkClass({ isActive }) {
        return isActive ? "site-nav__link site-nav__link--active" : "site-nav__link";
    }

    return (
        <header className="site-header">
            <div className="site-header__inner">
                <Link className="brand" to="/" onClick={closeMenu}>
                    <span className="brand__icon">
                        <Activity size={23} strokeWidth={2.4} />
                    </span>
                    <span className="brand__name">
                        ECG <strong>Annotator</strong>
                    </span>
                </Link>

                <button
                    className="nav-toggle"
                    type="button"
                    onClick={() => setMenuOpen(!menuOpen)}
                    aria-label={menuOpen ? "Close navigation menu" : "Open navigation menu"}
                    aria-expanded={menuOpen}
                    aria-controls="primary-navigation"
                >
                    {menuOpen ? <X size={22} /> : <Menu size={22} />}
                </button>

                <nav
                    id="primary-navigation"
                    className={menuOpen ? "site-nav site-nav--open" : "site-nav"}
                    aria-label="Main navigation"
                >
                    <NavLink to="/" end className={getNavLinkClass} onClick={closeMenu}>
                        Home
                    </NavLink>
                    <NavLink to="/classification" className={getNavLinkClass} onClick={closeMenu}>
                        Classification
                    </NavLink>
                    <NavLink to="/recordings" className={getNavLinkClass} onClick={closeMenu}>
                        Recordings
                    </NavLink>
                </nav>
            </div>
        </header>
    );
}

export default Navbar;
