import TrialSignupPage from "./pages/TrialSignupPage";
import StaffApp from "./components/StaffApp/StaffApp";

function App() {
  // Parents scan the QR code → /trial → only the sign-up form
  if (window.location.pathname.startsWith("/trial")) {
    return <TrialSignupPage />;
  }

  // Everything else → staff area
  return <StaffApp />;
}

export default App;