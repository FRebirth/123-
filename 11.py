import json
import os
from openai import OpenAI

class AutoCoderSystem:
    def __init__(self, api_key, base_url="https://api.openai.com/v1", model="gpt-4o"):
        """
        初始化多 Agent 协作系统
        """
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model

    def agent_1_requirements_analyst(self, prd_text):
        """
        Agent 1: 需求拆解 Agent
        负责将非结构化的自然语言 PRD 转化为结构化的 JSON 实体和接口定义
        """
        print("🚀 [Agent 1] 正在进行需求拆解与语义切片...")
        prompt = f"""
        你是一个资深产品架构师。请阅读以下产品需求文档(PRD)，提取出核心业务实体(Entities)和需要的接口(Endpoints)。
        必须以严格的 JSON 格式输出，包含 "entities" 和 "endpoints" 两个数组。
        
        PRD内容:
        {prd_text}
        """
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你输出的必须是纯 JSON 字符串。"},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"} # 强制输出 JSON
        )
        
        result = response.choices[0].message.content
        return json.loads(result)

    def agent_2_architect(self, requirements_json):
        """
        Agent 2: 架构设计 Agent
        接收 Agent 1 的 JSON，生成标准的 OpenAPI 规范 (YAML格式)
        """
        print("📐 [Agent 2] 正在根据提取的业务逻辑生成 OpenAPI 架构契约...")
        prompt = f"""
        你是一个后端架构师。请根据以下结构化的需求数据，设计一份符合 RESTful 规范的 OpenAPI 3.0 契约文档（YAML格式）。
        只需输出 YAML 内容，不需要任何解释文字。
        
        结构化需求数据:
        {json.dumps(requirements_json, ensure_ascii=False)}
        """
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}]
        )
        
        # 清理可能带有的 markdown 代码块标记
        yaml_content = response.choices[0].message.content
        return yaml_content.replace("```yaml", "").replace("```", "").strip()

    def agent_3_code_generator(self, openapi_yaml):
        """
        Agent 3: 代码生成 Agent
        接收 Agent 2 的架构契约，生成对应的 Controller 和 Service 层代码（以 Java SpringBoot 为例）
        """
        print("💻 [Agent 3] 正在根据 OpenAPI 契约编写底层微服务代码...")
        prompt = f"""
        你是一个高级 Java 工程师。请根据以下 OpenAPI 规范，生成 Spring Boot 框架下的微服务基础代码。
        请输出以下两个文件的完整代码：
        1. Controller 类 (包含 API 路由和 Swagger 注解)
        2. Service 接口类 (包含业务逻辑定义)
        
        请用 Markdown 格式区分文件。不需要过多解释。
        
        OpenAPI规范:
        {openapi_yaml}
        """
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content

    def run_pipeline(self, prd_text):
        """
        主控调度：执行长链推理与 Agent 协作
        """
        print("========== ⚙️ 自动化研发流水线启动 ==========\n")
        
        # 步骤 1：需求分析
        req_data = self.agent_1_requirements_analyst(prd_text)
        print("✅ 需求拆解完成！提取到的实体数:", len(req_data.get('entities', [])))
        
        # 步骤 2：架构设计
        api_doc = self.agent_2_architect(req_data)
        print("✅ OpenAPI 契约生成完毕！文件长度:", len(api_doc))
        
        # 步骤 3：代码生成
        final_code = self.agent_3_code_generator(api_doc)
        print("✅ 微服务底层代码生成完毕！\n")
        
        print("========== 📄 最终生成的代码产物 ==========\n")
        print(final_code)
        
        return final_code

# ================= 测试运行 =================
if __name__ == "__main__":
    # 请替换为你的真实 API KEY (建议将其设为环境变量)
    # 如果用国内大模型，如 DeepSeek，修改 base_url 为 https://api.deepseek.com/v1，model 为 deepseek-chat
    API_KEY = "sk-xxxxxxxxxxxxxxxxxxxxxxxx" 
    
    # 模拟输入：一份非结构化的 PRD 需求草稿
    sample_prd = """
    项目名称：轻量级员工请假系统
    我们需要一个请假管理的后台接口。
    1. 员工可以提交请假申请，需要包含字段：员工ID、请假类型(病假/事假)、开始时间、结束时间、请假理由。
    2. 管理员可以获取所有的请假申请列表，需要支持按状态(待审批/已通过/已拒绝)过滤。
    3. 管理员可以审批请假申请，通过传入请假单ID和审批结果(通过/拒绝)来更新状态。
    """
    
    # 初始化并运行系统
    # 填入你自己的 api_key 后解开下方注释即可运行
    
    system = AutoCoderSystem(api_key=API_KEY)
    # system.run_pipeline(sample_prd)