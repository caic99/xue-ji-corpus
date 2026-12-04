// KE-01 experimental exact-alias parser; MIT; not for clinical/default use.
function parse(query,entries){
  const chunks=query.split(/[，。；！？、,;!?]|但是|不过|但|而且/).filter(Boolean);
  let subject="unknown",time="current",timeBasis="default_presenting_context_not_explicit";const mentions=[],unmatched=[];
  const dictionary=[...entries].sort((a,b)=>b.text.length-a.text.length);
  for(const clause of chunks){
    if(/家族史|我妈|我爸|我母亲|我父亲|我孩子|妈妈|母亲|父亲|爸爸|孩子|家人|患者的家属/.test(clause))subject="other";
    else if(/^(?:现在|目前|以前|之前)?我(?!妈|爸|的母亲|的父亲)/.test(clause))subject="self";
    else if(/^患者(?!的家属)/.test(clause))subject="patient";
    if(/以前|之前|去年|曾经|既往/.test(clause)){time="past";timeBasis="explicit_marker"}
    if(/现在|目前|今天|这几天|最近/.test(clause)){time="current";timeBasis="explicit_marker"}
    const found=[];for(const v of dictionary){let at=clause.indexOf(v.text);if(at<0)continue;const end=at+v.text.length;if(found.some(m=>at<m.end&&end>m.start))continue;const prefix=clause.slice(0,at),suffix=clause.slice(end);let assertion=v.lexical_assertion==="absent"?"absent":"present";
      if(/是否|会不会|是不是|怀疑|可能|假如|如果|担心/.test(clause))assertion="uncertain";
      else if(/已好|好了|消失|不再|缓解了|已经没有/.test(suffix))assertion="resolved";
      else if(/(?:没有|并无|未见|否认|从未|不是|无|不)(?:明显|出现|感觉|觉得|再)?$/.test(prefix))assertion="absent";
      const eligible=assertion==="present"&&time==="current"&&["self","patient"].includes(subject);
      found.push({text:v.text,concept_id:v.concept_id,subject,time,time_basis:timeBasis,assertion,research_query_eligible:eligible,start:at,end});
    }
    if(found.length>1&&found.some(m=>m.assertion==="absent"||m.assertion==="uncertain")){
      for(const m of found)if(m.assertion==="present"){m.assertion="uncertain";m.research_query_eligible=false;m.guard_reason="multi_mention_scope_ambiguous"}
    }
    if(!found.length){
      unmatched.push(clause);
      if(/^(?:现在|目前|后来|已经)?(?:都|也)?(?:好了|消失了|没有了|不再有了|已经好了|缓解了)$/.test(clause)){
        const previous=mentions.filter(m=>m.subject===subject&&m.research_query_eligible);
        for(const m of previous){m.assertion=previous.length===1?"resolved":"uncertain";m.research_query_eligible=false;m.guard_reason="cross_clause_resolution_or_ambiguous_scope"}
      }
    }
    for(const m of found.sort((a,b)=>a.start-b.start))mentions.push({...m,clause});
  }
  return {mentions,unmatched};
}
module.exports={parse};
