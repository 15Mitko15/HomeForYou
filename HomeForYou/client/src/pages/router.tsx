import { BrowserRouter, Routes, Route } from "react-router-dom";
import { Header } from "../components/header";
import { PrivateOutlet } from "../outlets/PrivateOutlet";
import { PublicOutlet } from "../outlets/PublicOutlet";
import HomePage from "./home-page";
import LoginPage from "./login-page";
import RegisterPage from "./register-page";
import CreatePropertyPage from "./create-property-page";
import EditPropertyPage from "./edit-property-page";
import FavoritesPage from "./favorites-page";

export default function Router() {
  return (
    <BrowserRouter>
      <Header />
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route element={<PublicOutlet />}>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
        </Route>
        <Route element={<PrivateOutlet />}>
          <Route path="/create" element={<CreatePropertyPage />} />
          <Route path="/property/:id/edit" element={<EditPropertyPage />} />
          <Route path="/favorites" element={<FavoritesPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
