// // import Navbar from '../components/Navbar.jsx';
// // import Hero from '../components/landing/Hero.jsx';
// // import Progress from '../components/landing/Progress.jsx';
// // import Works from '../components/landing/Works.jsx';
// // import Founders from '../components/landing/Founders.jsx';
// // import Contact from '../components/landing/Contact.jsx';
// // import Footer from '../components/landing/Footer.jsx';


// // function LandingPage() {
// //     return (
// //         <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
// //             {/* Navigation */}
// //             <Navbar />

// //             {/* Hero Section */}
// //             <Hero />

// //             {/* Progress Section */}
// //             <Progress />

// //             {/* How It Works Section */}
// //             <Works />

// //             {/* Founders Section */}
// //             <Founders />

// //             {/* Contact Section */}
// //             <Contact />

// //             {/* Footer */}
// //             <Footer />
// //         </div>
// //     );
// // }

// // export default LandingPage;



// // import { Link } from "react-router-dom";

// // export default function LandingPage() {
// //   return (
// //     <div>
// //       {/* NAVBAR */}
// //       <nav
// //         style={{
// //           display: "flex",
// //           justifyContent: "space-between",
// //           padding: "20px 40px",
// //           background: "#111",
// //           color: "#fff",
// //         }}
// //       >
// //         <h2>PromptFlow</h2>

// //         <div style={{ display: "flex", gap: "20px" }}>
// //           {/* Wishlist removed */}
// //           <Link to="/login" style={{ color: "#fff", textDecoration: "none" }}>
// //             Login
// //           </Link>
// //           <Link to="/signup" style={{ color: "#fff", textDecoration: "none" }}>
// //             Sign Up
// //           </Link>
// //         </div>
// //       </nav>

// //       {/* HERO SECTION */}
// //       <section style={{ textAlign: "center", marginTop: "100px" }}>
// //         <h1>Build Powerful AI Automations</h1>
// //         <p>No technical headache. Just simple workflows.</p>

// //         <div style={{ marginTop: "30px" }}>
// //           <Link
// //             to="/signup"
// //             style={{
// //               padding: "10px 20px",
// //               background: "black",
// //               color: "white",
// //               marginRight: "10px",
// //               textDecoration: "none",
// //             }}
// //           >
// //             Get Started
// //           </Link>

// //           <Link
// //             to="/login"
// //             style={{
// //               padding: "10px 20px",
// //               border: "1px solid black",
// //               textDecoration: "none",
// //               color: "black",
// //             }}
// //           >
// //             Login
// //           </Link>
// //         </div>
// //       </section>
// //     </div>
// //   );
// // }

// import { Link } from "react-router-dom";

// export default function Landing() {
//   return (
//     <div className="min-h-screen bg-gradient-to-br from-purple-900 via-purple-800 to-purple-700 text-white">
      
//       {/* Navbar */}
//       <nav className="flex justify-between items-center px-10 py-5">
//         <h1 className="text-2xl font-bold">PromptFlow</h1>
//         <div className="space-x-6">
//           <Link to="/login" className="hover:text-purple-300">Login</Link>
//           <Link 
//             to="/signup"
//             className="bg-white text-purple-700 px-4 py-2 rounded-lg font-semibold hover:bg-purple-100"
//           >
//             Sign Up
//           </Link>
//         </div>
//       </nav>

//       {/* Hero Section */}
//       <section className="flex flex-col items-center text-center mt-28 px-6">
//         <h2 className="text-5xl font-extrabold leading-tight">
//           Build AI Automations <br /> Without Coding
//         </h2>

//         <p className="mt-6 text-lg text-purple-200 max-w-2xl">
//           PromptFlow helps you create powerful AI workflows using simple prompts.
//           No technical headache. Just clean, smart automation.
//         </p>

//         <div className="mt-10 flex gap-6">
//           <Link
//             to="/signup"
//             className="bg-white text-purple-700 px-8 py-3 rounded-xl font-bold hover:bg-purple-100"
//           >
//             Get Started Free
//           </Link>

//           <Link
//             to="/login"
//             className="border border-white px-8 py-3 rounded-xl font-bold hover:bg-white hover:text-purple-700"
//           >
//             Login
//           </Link>
//         </div>
//       </section>

//       {/* Features */}
//       <section className="mt-32 grid grid-cols-1 md:grid-cols-3 gap-10 px-16 pb-20">
//         <div className="bg-purple-800 p-6 rounded-xl">
//           <h3 className="text-xl font-bold mb-3">Fast Setup</h3>
//           <p className="text-purple-200">
//             Create workflows in minutes with prebuilt AI templates.
//           </p>
//         </div>

//         <div className="bg-purple-800 p-6 rounded-xl">
//           <h3 className="text-xl font-bold mb-3">AI Powered</h3>
//           <p className="text-purple-200">
//             Use GPT-powered logic to automate real business tasks.
//           </p>
//         </div>

//         <div className="bg-purple-800 p-6 rounded-xl">
//           <h3 className="text-xl font-bold mb-3">🔒 Secure</h3>
//           <p className="text-purple-200">
//             Your workflows and data stay private and protected.
//           </p>
//         </div>
//       </section>
//     </div>
//   );
//} 
import { Link } from "react-router-dom";

export default function Landing() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-700 to-indigo-700 text-white">
      
      {/* NAVBAR */}
      <nav className="flex justify-between items-center px-12 py-6">
        <h1 className="text-2xl font-bold">PromptFlow</h1>
        <div className="space-x-6">
          <Link to="/login" className="hover:text-purple-200">Login</Link>
          <Link
            to="/signup"
            className="bg-white text-purple-700 px-4 py-2 rounded-lg font-semibold hover:bg-purple-100"
          >
            Sign Up
          </Link>
        </div>
      </nav>

      {/* HERO */}
      <section className="text-center mt-28 px-6">
        <h2 className="text-5xl font-extrabold leading-tight max-w-4xl mx-auto">
          Build Powerful AI Automations <br /> Without Technical Complexity
        </h2>

        <p className="mt-6 text-lg text-purple-100 max-w-2xl mx-auto">
          PromptFlow helps teams design, automate, and scale AI-powered workflows
          faster with clarity and control.
        </p>
      </section>

      {/* FEATURES */}
      <section className="mt-32 grid md:grid-cols-3 gap-10 px-16 pb-24">
        <div className="bg-white/10 p-6 rounded-xl">
          <h3 className="text-xl font-bold mb-2">Fast Setup</h3>
          <p className="text-purple-100">
            Create automation flows in minutes with intuitive design.
          </p>
        </div>

        <div className="bg-white/10 p-6 rounded-xl">
          <h3 className="text-xl font-bold mb-2">AI Powered</h3>
          <p className="text-purple-100">
            Use intelligent prompts to automate decisions and actions.
          </p>
        </div>

        <div className="bg-white/10 p-6 rounded-xl">
          <h3 className="text-xl font-bold mb-2">Enterprise Ready</h3>
          <p className="text-purple-100">
            Secure, scalable and built for modern teams.
          </p>
        </div>
      </section>
    </div>
  );
}