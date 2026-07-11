from Database.mongo import MongoDBConnector
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from prompts import JOB_ANALYSIS_PROMPT, RESUME_ANALYSIS_PROMPT
from schema import JDAnalysis, ResumeAnalysis
from loguru import logger
from settings import settings
import asyncio


class Evaluator:
    def __init__(self, interview_id):
        self.interview_id = interview_id
        self.model = ChatOpenAI(
            model=settings.LLM_MODEL_NAME,
            api_key=settings.OPENAI_API_KEY,
            temperature=0,
            max_tokens=4000,
            model_kwargs={"response_format": {"type": "json_object"}}
        )

    async def evaluate_interview(self) -> None:
        
        try:
            interview = await self.__fetch("interviews", self.interview_id)
            messages_list = interview.get("messages", "")


            logger.info("Messages retrieved")

            return messages_list   
        except Exception as e:
            logger.error("Failed to retrieve interview messages")
            raise 

    async def evaluate_resume(self, resume_information: str, job_requirements: JDAnalysis):
        parser = PydanticOutputParser(pydantic_object=ResumeAnalysis)

        prompt = PromptTemplate(template = RESUME_ANALYSIS_PROMPT,
                                partial_variables={
                                    "resume_information": resume_information,
                                    "Job_requirements": str(job_requirements.model_dump())
                                })

        chain = prompt | self.model | parser 

        result = await chain.ainvoke({})

        final_score = await self.calculate_score(result.model_dump())

        logger.info(f"Final Score: {final_score}")

        return final_score, result

    async def analyze_jd(self, job_description):
        parser = PydanticOutputParser(pydantic_object=JDAnalysis)

        prompt = PromptTemplate(template = JOB_ANALYSIS_PROMPT,
                                partial_variables={
                                    "Job_description": job_description
                                })

        chain = prompt | self.model | parser 

        result = await chain.ainvoke({})

        return result

    async def calculate_score(self, analysis):
        """
            Calculates a simple score by counting the number of true values in all boolean fields.
            Returns a string in format "X/Y" where X is the count of true values and Y is the total number of boolean fields.
        """
        try:
            score_map = {"true": 1, "false": 0, "fair": 0.5}
            
            # Initialize counters
            true_count = 0
            total_fields = 0
            
            # Get the requirement match section
            requirement_match = analysis.get("requirement_match", {})
        
            # Count in must_have_requirements
            must_have = requirement_match.get("must_have_requirements", {})
        
            # Technical skills
            tech_skills = must_have.get("technical_skills", {})
            true_count += sum(score_map[v.lower()] for v in tech_skills.values() if v.lower() in score_map)
            total_fields += len(tech_skills)
        
            # Experience and qualifications
            if isinstance(must_have.get("experience"), bool):
                if must_have["experience"]:
                    true_count += score_map[must_have["experience"]]
                total_fields += 1
            
            if isinstance(must_have.get("qualifications"), bool):
                if must_have["qualifications"]:
                    true_count += score_map[must_have["qualifications"]]
                total_fields += 1
        
            # Core responsibilities
            core_resp = must_have.get("core_responsibilities", {})
            true_count += sum(score_map[v.lower()] for v in core_resp.values() if v.lower() in score_map)
            total_fields += len(core_resp)
        
            # Count in good_to_have_requirements
            good_to_have = requirement_match.get("good_to_have_requirements", {})
            add_skills = good_to_have.get("additional_skills", {})
            true_count += sum(score_map[v.lower()] for v in add_skills.values() if v.lower() in score_map)
            total_fields += len(add_skills)
        
            # Count in additional_screening_criteria
            screening = requirement_match.get("additional_screening_criteria", {})
            true_count += sum(score_map[v.lower()] for v in screening.values() if v.lower() in score_map)
            total_fields += len(screening)
        
            # Return score as "X/Y"
            return f"{true_count}/{total_fields}"
        
        except Exception as e:
            logger.error("Failed to calculate score")
            raise 


    async def __fetch(self, collection: str, id: str):
        """
        This is a helper function to fetch documents from the mongodb database
        """

        try:
            collection = await MongoDBConnector.get_collection(collection)
            return await collection.find_one({"id": id})
        except Exception as e:
            logger.error("Failed to retrieve document")
            raise


if __name__ == "__main__":
    messages = asyncio.run(Evaluator().evaluate_interviews(interview_id="0a19d84b-6da3-4c16-93c9-79ca0097d118"))
    logger.info(messages)