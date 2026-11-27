import HeroSection from "../components/home/HeroSection.jsx";
import HowItWorksSection from "../components/home/HowItWorksSection.jsx";
import BeatTypesSection from "../components/home/BeatTypesSection.jsx";
import ClosingSection from "../components/home/ClosingSection.jsx";
import "../components/home/home.css";

function HomePage() {
    return (
        <main className="home-page">
            <HeroSection />
            <HowItWorksSection />
            <BeatTypesSection />
            <ClosingSection />
        </main>
    );
}

export default HomePage;
