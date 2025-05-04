import Link from 'next/link';
import { useAuth } from '../contexts/AuthContext';

export default function LoginButton() {
    const { isLoggedIn, logout } = useAuth();

    return (
        <div>
            {isLoggedIn ? (
                <button
                    onClick={logout}
                    className="text-gray-600 hover:text-gray-900 dark:text-gray-400 dark:hover:text-gray-200 font-medium transition-colors"
                >
                    Logout
                </button>
            ) : (
                <div className="flex gap-3">
                    <Link
                        href="/login"
                        className="text-gray-600 hover:text-gray-900 dark:text-gray-400 dark:hover:text-gray-200 font-medium transition-colors"
                    >
                        Login
                    </Link>
                    <Link
                        href="/signup"
                        className="text-blue-600 hover:text-blue-800 dark:text-blue-400 dark:hover:text-blue-300 font-medium transition-colors"
                    >
                        Sign Up
                    </Link>
                </div>
            )}
        </div>
    );
}
