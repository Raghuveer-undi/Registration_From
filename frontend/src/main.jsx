import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Navigate, Route, Routes } from "react-router";
import ActivityPage from "./admin/ActivityPage";
import AnnouncementsPage from "./admin/AnnouncementsPage";
import AdminDashboardPage from "./admin/DashboardPage";
import EditUserPage from "./admin/EditUserPage";
import RequestPage from "./admin/RequestPage";
import AdminRequestsPage from "./admin/RequestsPage";
import UserPage from "./admin/UserPage";
import UsersPage from "./admin/UsersPage";
import AreaLayout from "./AreaLayout";
import ForgotPasswordPage from "./ForgotPasswordPage";
import LoginPage from "./LoginPage";
import ProfilePage from "./ProfilePage";
import RegistrationForm from "./RegistrationForm";
import ResetPasswordPage from "./ResetPasswordPage";
import DashboardPage from "./user/DashboardPage";
import RequestsPage from "./user/RequestsPage";
import "./styles.css";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegistrationForm />} />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        <Route path="/reset-password" element={<ResetPasswordPage />} />

        <Route path="/" element={<AreaLayout key="user" />}>
          <Route index element={<DashboardPage />} />
          <Route path="requests" element={<RequestsPage />} />
          <Route path="profile" element={<ProfilePage />} />
        </Route>

        <Route path="/superadmin" element={<AreaLayout key="superadmin" superadmin />}>
          <Route index element={<AdminDashboardPage />} />
          <Route path="users" element={<UsersPage />} />
          <Route path="users/:id" element={<UserPage />} />
          <Route path="users/:id/edit" element={<EditUserPage />} />
          <Route path="requests" element={<AdminRequestsPage />} />
          <Route path="requests/:id" element={<RequestPage />} />
          <Route path="announcements" element={<AnnouncementsPage />} />
          <Route path="activity" element={<ActivityPage />} />
          <Route path="profile" element={<ProfilePage />} />
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  </StrictMode>
);
