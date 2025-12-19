"""
QA Agent
Responsible for answering questions based on retrieved context
"""
from typing import Dict, Any, List
import google.genai as genai
from google.genai import types

from app.agents.base_agent import BaseAgent
from app.utils.exceptions import AgentError


class QAAgent(BaseAgent):
    """
    QA (Question Answering) Agent - Third agent in the pipeline
    
    Responsibilities:
    1. Receive question and relevant context chunks
    2. Construct context-aware prompt
    3. Generate answer using GPT-4o-mini
    4. Return answer with source attribution
    
    Input:
        - question: User's question
        - context_chunks: List of relevant text chunks with metadata
        - document_id: Document identifier (optional, for logging)
    
    Output:
        - answer: Generated answer
        - sources: List of source chunks used
        - confidence: Confidence score (based on context relevance)
        - model: Model used for generation
    """
    
    def __init__(
        self,
        gemini_api_key: str,
        chat_model: str = "gemini-2.5-flash",
        max_context_chunks: int = 5
    ):
        """
        Initialize QA Agent
        
        Args:
            gemini_api_key: Google Gemini API key
            chat_model: Gemini chat model name
            max_context_chunks: Maximum number of context chunks to use
        """
        super().__init__("QAAgent")
        self.chat_model = chat_model
        self.max_context_chunks = max_context_chunks
        
        # Initialize Gemini with new SDK
        self.client = genai.Client(api_key=gemini_api_key)
        
        self.logger.info(f"Using chat model: {chat_model}")
    
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate answer to question based on context
        
        Args:
            input_data: Dictionary with:
                - question: User's question
                - context_chunks: List of dicts with 'text' and 'score'
                - document_id: Document identifier (optional)
        
        Returns:
            Dictionary with answer and metadata
            
        Raises:
            AgentError: If answer generation fails
        """
        try:
            # Validate input
            self.validate_input(input_data, ['question', 'context_chunks'])
            
            question = input_data['question']
            context_chunks = input_data['context_chunks']
            document_id = input_data.get('document_id', 'unknown')
            
            self.log_start(f"answer generation for document {document_id}")
            
            # Step 1: Prepare context
            context, sources = self._prepare_context(context_chunks)
            
            # Step 2: Build prompt
            prompt = self._build_prompt(question, context)
            
            # Step 3: Generate answer
            answer = self._generate_answer(prompt)
            
            # Step 4: Calculate confidence
            confidence = self._calculate_confidence(context_chunks)
            
            result = {
                'question': question,
                'answer': answer,
                'sources': sources,
                'confidence': confidence,
                'model': self.chat_model,
                'status': 'success'
            }
            
            self.log_success(
                "answer generation",
                f"confidence: {confidence:.1f}%"
            )
            
            return result
            
        except Exception as e:
            self.log_error("answer generation", e)
            raise AgentError(self.agent_name, str(e))
    
    def _prepare_context(
        self,
        context_chunks: List[Dict[str, Any]]
    ) -> tuple[str, List[Dict[str, Any]]]:
        """
        Prepare context from chunks
        
        Args:
            context_chunks: List of chunks with text and scores
            
        Returns:
            Tuple of (formatted_context, source_list)
        """
        # Limit to max chunks
        chunks = context_chunks[:self.max_context_chunks]
        
        # Format context
        context_parts = []
        sources = []
        
        for i, chunk in enumerate(chunks, 1):
            # Add to context
            context_parts.append(f"[Context {i}]\n{chunk['text']}\n")
            
            # Add to sources (convert score to percentage)
            score = chunk.get('score', 0.0)
            sources.append({
                'chunk_id': chunk.get('chunk_id'),
                'text': chunk['text'][:200] + '...' if len(chunk['text']) > 200 else chunk['text'],
                'relevance_score': round(score * 100, 1),
                'page_number': chunk.get('page_number')
            })
        
        context = '\n'.join(context_parts)
        
        return context, sources
    
    def _build_prompt(self, question: str, context: str) -> str:
        """
        Build prompt for GPT
        
        Uses RAG (Retrieval-Augmented Generation) pattern:
        1. Provide context from documents
        2. Ask question
        3. Instruct to answer based only on context
        
        Args:
            question: User's question
            context: Formatted context from chunks
            
        Returns:
            Complete prompt string
        """
        prompt = f"""You are a helpful assistant that answers questions based on provided context.

Context from the document:
{context}

Question: {question}

Instructions:
1. Answer the question based ONLY on the context provided above
2. If the context doesn't contain enough information to answer, say "I don't have enough information to answer this question based on the provided document."
3. Be concise and specific
4. Quote relevant parts of the context when appropriate
5. Do not make up information or use external knowledge

Answer:"""
        
        return prompt
    
    def _generate_answer(self, prompt: str) -> str:
        """
        Generate answer using Google Gemini API
        
        Args:
            prompt: Complete prompt with context and question
            
        Returns:
            Generated answer
            
        Raises:
            Exception: If API call fails
        """
        try:
            # Add system instruction to the prompt
            full_prompt = """You are a helpful assistant that answers questions based on provided document context. Always cite the context when answering.

""" + prompt
            
            response = self.client.models.generate_content(
                model=self.chat_model,
                contents=full_prompt,
                config=types.GenerateContentConfig(
                    temperature=0.3,
                    max_output_tokens=500,
                    top_p=0.9
                )
            )
            
            answer = response.text.strip()
            
            self.logger.info(f"Generated answer ({len(answer)} characters)")
            return answer
            
        except Exception as e:
            self.logger.error(f"Answer generation failed: {e}")
            raise Exception(f"Failed to generate answer: {str(e)}")
    
    def _calculate_confidence(self, context_chunks: List[Dict[str, Any]]) -> float:
        """
        Calculate confidence score based on context relevance
        
        Uses the average relevance score of top chunks
        
        Args:
            context_chunks: List of chunks with scores
            
        Returns:
            Confidence score (0-100 as percentage)
        """
        if not context_chunks:
            return 0.0
        
        # Use top chunks for confidence calculation
        top_chunks = context_chunks[:self.max_context_chunks]
        
        # Average the relevance scores
        scores = [chunk.get('score', 0.0) for chunk in top_chunks]
        confidence = sum(scores) / len(scores) if scores else 0.0
        
        # Convert to percentage (0-100)
        return round(confidence * 100, 1)
    
    def validate_question(self, question: str) -> bool:
        """
        Validate question format
        
        Args:
            question: Question text
            
        Returns:
            True if valid, False otherwise
        """
        # Basic validation
        if not question or len(question.strip()) < 3:
            return False
        
        # Check if it's too long (> 500 characters)
        if len(question) > 500:
            return False
        
        return True
