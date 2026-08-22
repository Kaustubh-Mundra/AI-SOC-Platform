import React from 'react';
import { useAuth } from '../context/AuthContext';

const Users: React.FC = () => {
  const { user } = useAuth();

  if (user?.role !== 'admin') {
    return <div className="error">Access denied. Admin only.</div>;
  }

  return (
    <div className="page">
      <div className="page-header">
        <h1>User Management</h1>
        <p>Admin only - Manage users and roles</p>
      </div>
      <div className="empty-state">
        User management functionality requires additional backend endpoints.
        This page is a placeholder for future admin user management features.
      </div>
    </div>
  );
};

export default Users;
