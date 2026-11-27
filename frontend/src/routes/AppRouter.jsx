import { lazy, Suspense } from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";

import AppLayout from "../components/layout/AppLayout.jsx";
const HomePage = lazy(() => import("../pages/HomePage.jsx"));
const ClassificationPage = lazy(() => import("../pages/ClassificationPage.jsx"));
const RecordingsPage = lazy(() => import("../pages/RecordingsPage.jsx"));
const RecordDetailsPage = lazy(() => import("../pages/RecordDetailsPage.jsx"));
const NotFoundPage = lazy(() => import("../pages/NotFoundPage.jsx"));

function AppRouter() {
    return (
        <BrowserRouter>
            <Routes>
                <Route element={<AppLayout />}>
                    <Route path="/" element={<Suspense fallback={<div className="app-route-loading" role="status">Loading page...</div>}><HomePage /></Suspense>} />
                    <Route path="/classification" element={<Suspense fallback={<div className="app-route-loading" role="status">Loading page...</div>}><ClassificationPage /></Suspense>} />
                    <Route path="/recordings" element={<Suspense fallback={<div className="app-route-loading" role="status">Loading page...</div>}><RecordingsPage /></Suspense>} />
                    <Route path="/recordings/:recordId" element={<Suspense fallback={<div className="app-route-loading" role="status">Loading page...</div>}><RecordDetailsPage /></Suspense>} />
                    <Route path="*" element={<Suspense fallback={<div className="app-route-loading" role="status">Loading page...</div>}><NotFoundPage /></Suspense>} />
                </Route>
            </Routes>
        </BrowserRouter>
    );
}

export default AppRouter;
