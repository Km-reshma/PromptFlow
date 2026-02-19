// // // import Signup from '../../components/auth/signup';

// // // const SignupPage = () => {
// // //   return <Signup />;
// // // };

// // // export default SignupPage;

// // export default function Signup() {
// //   return (
// //     <div className="min-h-screen flex items-center justify-center bg-purple-900 text-white">
// //       <div className="bg-purple-800 p-8 rounded-xl w-96">
// //         <h2 className="text-2xl font-bold mb-6 text-center">Sign Up</h2>

// //         <input
// //           type="text"
// //           placeholder="Name"
// //           className="w-full mb-4 px-4 py-2 rounded text-black"
// //         />

// //         <input
// //           type="email"
// //           placeholder="Email"
// //           className="w-full mb-4 px-4 py-2 rounded text-black"
// //         />

// //         <input
// //           type="password"
// //           placeholder="Password"
// //           // className="w-full mb-6 px-4 py-2 rounded text-black"
// //         />

// //         <button className="w-full bg-white text-purple-700 py-2 rounded font-bold">
// //           Create Account
// //         </button>
// //       </div>
// //     </div>
// //   );
// // }
// import { useState } from "react";

// export default function SignupPage() {
//   const [form, setForm] = useState({
//     name: "",
//     email: "",
//     password: "",
//     phone: ""
//   });

//   const handleChange = (e) => {
//     setForm({ ...form, [e.target.name]: e.target.value });
//   };

//   const handleSubmit = (e) => {
//     e.preventDefault();
//     alert("Account Created Successfully (Frontend Only)");
//     console.log(form);
//   };

//   return (
//     <div className="min-h-screen flex items-center justify-center bg-indigo-50">
//       <form
//         onSubmit={handleSubmit}
//         className="bg-white p-8 rounded-xl shadow-lg w-96"
//       >
//         <h2 className="text-2xl font-bold text-center text-indigo-600 mb-6">
//           Create Account
//         </h2>

//         <input
//           type="text"
//           name="name"
//           placeholder="Full Name"
//           required
//           onChange={handleChange}
//           className="w-full mb-4 p-2 border rounded"
//         />

//         <input
//           type="email"
//           name="email"
//           placeholder="Email"
//           required
//           onChange={handleChange}
//           className="w-full mb-4 p-2 border rounded"
//         />

//         <input
//           type="password"
//           name="password"
//           placeholder="Password"
//           required
//           onChange={handleChange}
//           className="w-full mb-4 p-2 border rounded"
//         />

//         <input
//           type="tel"
//           name="phone"
//           placeholder="Phone Number"
//           required
//           onChange={handleChange}
//           className="w-full mb-6 p-2 border rounded"
//         />

//         <button className="w-full bg-indigo-600 text-white py-2 rounded hover:bg-indigo-700">
//           Sign Up
//         </button>
//       </form>
//     </div>
//   );
// }



import Signup from '../../components/auth/signup';

const SignupPage = () => {
  return <Signup />;
};

export default SignupPage;















// import { useState } from "react";

// export default function Signup() {
//   const [form, setForm] = useState({
//     name: "",
//     email: "",
//     password: "",
//     phone: ""
//   });

//   const handleChange = (e) =>
//     setForm({ ...form, [e.target.name]: e.target.value });

//   const handleSubmit = (e) => {
//     e.preventDefault();
//     alert("Account created successfully (Frontend Demo)");
//   };

//   return (
//     <div className="min-h-screen flex items-center justify-center bg-purple-50">
//       <form
//         onSubmit={handleSubmit}
//         className="bg-white p-8 rounded-xl shadow-lg w-96"
//       >
//         <h2 className="text-2xl font-bold text-center text-purple-700 mb-6">
//           Create Your Account
//         </h2>

//         <input name="name" placeholder="Full Name" onChange={handleChange}
//           className="w-full mb-4 p-2 border rounded" required />

//         <input name="email" type="email" placeholder="Email" onChange={handleChange}
//           className="w-full mb-4 p-2 border rounded" required />

//         <input name="password" type="password" placeholder="Password" onChange={handleChange}
//           className="w-full mb-4 p-2 border rounded" required />

//         <input name="phone" placeholder="Phone Number" onChange={handleChange}
//           className="w-full mb-6 p-2 border rounded" required />

//         <button className="w-full bg-purple-700 text-white py-2 rounded hover:bg-purple-800">
//           Sign Up
//         </button>
//       </form>
//     </div>
//   );
// }