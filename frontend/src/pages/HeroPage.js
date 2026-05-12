import React from 'react';
import { motion } from 'framer-motion';

export default function HeroPage({ onStart }) {
  return (
    <div style={{
      minHeight:'100vh', display:'flex', flexDirection:'column',
      alignItems:'center', justifyContent:'center', textAlign:'center',
      padding:'40px 24px', position:'relative', overflow:'hidden',
      background:'radial-gradient(ellipse 90% 70% at 50% -10%, #052e16 0%, #050a05 65%)',
    }}>
      {/* Grid bg */}
      <div style={{position:'absolute',inset:0,backgroundImage:'linear-gradient(rgba(74,222,128,0.04) 1px,transparent 1px),linear-gradient(90deg,rgba(74,222,128,0.04) 1px,transparent 1px)',backgroundSize:'60px 60px',pointerEvents:'none'}}/>
      {/* Glow blobs */}
      <div style={{position:'absolute',top:'-10%',left:'-5%',width:500,height:500,borderRadius:'50%',background:'radial-gradient(circle,rgba(74,222,128,0.1),transparent 70%)',pointerEvents:'none'}}/>
      <div style={{position:'absolute',bottom:'-15%',right:'-5%',width:550,height:550,borderRadius:'50%',background:'radial-gradient(circle,rgba(22,163,74,0.08),transparent 70%)',pointerEvents:'none'}}/>

      <motion.div initial={{opacity:0,y:40}} animate={{opacity:1,y:0}} transition={{duration:0.85,ease:[0.22,1,0.36,1]}} style={{zIndex:1,maxWidth:680}}>

        <motion.div initial={{opacity:0,scale:0.85}} animate={{opacity:1,scale:1}} transition={{delay:0.2}}
          style={{display:'inline-flex',alignItems:'center',gap:8,background:'rgba(74,222,128,0.1)',border:'1px solid rgba(74,222,128,0.25)',borderRadius:999,padding:'6px 18px',marginBottom:28,fontSize:12,fontWeight:600,letterSpacing:'0.1em',textTransform:'uppercase',color:'#4ade80'}}
        >
          <span style={{width:6,height:6,borderRadius:'50%',background:'#4ade80',boxShadow:'0 0 10px #4ade80',animation:'pulse 2s infinite'}}/>
          AI-Powered Precision Agriculture
        </motion.div>

        <h1 style={{fontFamily:'var(--font-h)',fontSize:'clamp(2.8rem,7vw,5rem)',fontWeight:800,letterSpacing:'-0.03em',lineHeight:1.05,marginBottom:20}}>
          Smart Crop<br/>
          <span style={{background:'linear-gradient(135deg,#4ade80,#a3e635)',WebkitBackgroundClip:'text',WebkitTextFillColor:'transparent'}}>
            Recommendations
          </span>
        </h1>

        <p style={{fontSize:'clamp(1rem,2.2vw,1.15rem)',color:'#86efac',lineHeight:1.75,fontWeight:300,maxWidth:500,margin:'0 auto 44px'}}>
          Upload a soil photo, share your location — our hybrid CNN + ML model recommends the best crops for maximum yield and profit.
        </p>

        <motion.button
          whileHover={{scale:1.05,boxShadow:'0 0 48px rgba(74,222,128,0.45)'}}
          whileTap={{scale:0.97}}
          onClick={onStart}
          style={{cursor:'pointer',padding:'16px 52px',fontSize:'1rem',fontFamily:'var(--font-h)',fontWeight:700,letterSpacing:'0.05em',color:'#050a05',background:'linear-gradient(135deg,#4ade80,#16a34a)',border:'none',borderRadius:999,boxShadow:'0 4px 28px rgba(74,222,128,0.3)'}}
        >
          Start Analysis →
        </motion.button>

        <motion.div initial={{opacity:0,y:16}} animate={{opacity:1,y:0}} transition={{delay:0.55}}
          style={{display:'flex',gap:36,justifyContent:'center',marginTop:64,flexWrap:'wrap'}}
        >
          {[['23','Crop Types'],['91%','ML Accuracy'],['Live','Weather'],['Hybrid','CNN + RF']].map(([v,l])=>(
            <div key={l} style={{textAlign:'center'}}>
              <div style={{fontFamily:'var(--font-h)',fontWeight:800,fontSize:'1.6rem',color:'#4ade80'}}>{v}</div>
              <div style={{fontSize:'0.72rem',color:'#6b7280',marginTop:2,letterSpacing:'0.07em',textTransform:'uppercase'}}>{l}</div>
            </div>
          ))}
        </motion.div>
      </motion.div>
    </div>
  );
}
