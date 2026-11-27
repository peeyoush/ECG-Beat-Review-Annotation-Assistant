import { Outlet } from "react-router-dom";
import Navbar from "./Navbar.jsx";
import Footer from "./Footer.jsx";
import "./layout.css";

function AppLayout() {
    return (
        <div className="app-shell">
            <Navbar />

            <div className="app-main">
                <Outlet />
            </div>

            <Footer />
        </div>
    );
}

export default AppLayout;
