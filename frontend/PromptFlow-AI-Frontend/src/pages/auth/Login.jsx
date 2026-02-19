// export default function Login() {
//   return (
//     <div className="min-h-screen flex items-center justify-center bg-purple-900 text-white">
//       <div className="bg-purple-800 p-8 rounded-xl w-96">
//         <h2 className="text-2xl font-bold mb-6 text-center">Login</h2>

//         <input
//           type="email"
//           placeholder="Email"
//           className="w-full mb-4 px-4 py-2 rounded text-black"
//         />

//         <input
//           type="password"
//           placeholder="Password"
//           className="w-full mb-6 px-4 py-2 rounded text-black"
//         />

//         <button className="w-full bg-white text-purple-700 py-2 rounded font-bold">
//           Login
//         </button>
//       </div>
//     </div>
//   );
// }

// import { useState } from "react";

// export default function LoginPage() {
//   const [email, setEmail] = useState("");
//   const [password, setPassword] = useState("");

//   const handleLogin = (e) => {
//     e.preventDefault();
//     alert("Login Successful (Frontend Only)");
//   };

//   return (
//     <div className="min-h-screen flex items-center justify-center bg-indigo-50">
//       <form
//         onSubmit={handleLogin}
//         className="bg-white p-8 rounded-xl shadow-lg w-96"
//       >
//         <h2 className="text-2xl font-bold text-center text-indigo-600 mb-6">
//           Login
//         </h2>

//         <input
//           type="email"
//           placeholder="Email"
//           required
//           onChange={(e) => setEmail(e.target.value)}
//           className="w-full mb-4 p-2 border rounded"
//         />

//         <input
//           type="password"
//           placeholder="Password"
//           required
//           onChange={(e) => setPassword(e.target.value)}
//           className="w-full mb-6 p-2 border rounded"
//         />

//         <button className="w-full bg-indigo-600 text-white py-2 rounded hover:bg-indigo-700">
//           Login
//         </button>
//       </form>
//     </div>
//   );
// }


import Login from '../../components/auth/login';

const LoginPage = () => {
  return <Login />;
};

export default LoginPage;











// export default function Login() {
//   return (
//     <div className="min-h-screen flex items-center justify-center bg-purple-50">
//       <div className="bg-white p-8 rounded-xl shadow-lg w-96">
//         <h2 className="text-2xl font-bold text-center text-purple-700 mb-6">
//           Sign In
//         </h2>

//         <input type="email" placeholder="Email"
//           className="w-full mb-4 p-2 border rounded" />

//         <input type="password" placeholder="Password"
//           className="w-full mb-6 p-2 border rounded" />

//         <button className="w-full bg-purple-700 text-white py-2 rounded hover:bg-purple-800">
//           Login
//         </button>
//       </div>
//     </div>
//   );
// }