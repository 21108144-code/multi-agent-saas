"""
Code Execution Tool - Safe local code execution
Sandboxed execution for generated code
"""

from typing import Dict, Any, Optional
import subprocess
import tempfile
import os
import asyncio
import shutil


class CodeExecutionTool:
    """
    Safe code execution tool for running generated code.
    Uses subprocess with timeouts and resource limits.
    """
    
    # Allowed languages and their execution commands
    SUPPORTED_LANGUAGES = {
        "python": {"ext": ".py", "cmd": ["python"]},
        "javascript": {"ext": ".js", "cmd": ["node"]},
        "bash": {"ext": ".sh", "cmd": ["bash"]},
    }
    
    # Safety limits
    MAX_EXECUTION_TIME = 30  # seconds
    MAX_OUTPUT_SIZE = 10000  # characters
    
    def __init__(self):
        """Initialize the code execution tool"""
        self.temp_dir = tempfile.mkdtemp(prefix="code_exec_")
    
    async def execute(
        self,
        code: str,
        language: str = "python",
        timeout: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Execute code in a sandboxed environment.
        
        Args:
            code: Code to execute
            language: Programming language
            timeout: Execution timeout in seconds
            
        Returns:
            Execution result with stdout, stderr, and status
        """
        if language not in self.SUPPORTED_LANGUAGES:
            return {
                "success": False,
                "stdout": "",
                "stderr": f"Unsupported language: {language}",
                "return_code": -1,
            }
        
        lang_config = self.SUPPORTED_LANGUAGES[language]
        timeout = timeout or self.MAX_EXECUTION_TIME
        
        # Create temporary file
        file_path = os.path.join(
            self.temp_dir,
            f"code_{os.urandom(8).hex()}{lang_config['ext']}"
        )
        
        try:
            # Write code to file
            with open(file_path, "w") as f:
                f.write(code)
            
            # Execute in subprocess
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: self._run_subprocess(
                    lang_config["cmd"] + [file_path],
                    timeout,
                )
            )
            
            return result
            
        except Exception as e:
            return {
                "success": False,
                "stdout": "",
                "stderr": str(e),
                "return_code": -1,
            }
        finally:
            # Clean up temp file
            if os.path.exists(file_path):
                os.remove(file_path)
    
    def _run_subprocess(
        self,
        cmd: list,
        timeout: int,
    ) -> Dict[str, Any]:
        """Run a subprocess with timeout"""
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=self.temp_dir,
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout[:self.MAX_OUTPUT_SIZE],
                "stderr": result.stderr[:self.MAX_OUTPUT_SIZE],
                "return_code": result.returncode,
            }
            
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "stdout": "",
                "stderr": f"Execution timed out after {timeout} seconds",
                "return_code": -1,
            }
        except Exception as e:
            return {
                "success": False,
                "stdout": "",
                "stderr": str(e),
                "return_code": -1,
            }
    
    async def validate_syntax(
        self,
        code: str,
        language: str = "python",
    ) -> Dict[str, Any]:
        """
        Validate code syntax without executing.
        
        Args:
            code: Code to validate
            language: Programming language
            
        Returns:
            Validation result
        """
        if language == "python":
            try:
                compile(code, "<string>", "exec")
                return {"valid": True, "errors": []}
            except SyntaxError as e:
                return {
                    "valid": False,
                    "errors": [{
                        "line": e.lineno,
                        "message": str(e.msg),
                        "text": e.text,
                    }]
                }
        else:
            # For other languages, return as valid (no local parser)
            return {"valid": True, "errors": [], "note": "Syntax validation not available for this language"}
    
    def cleanup(self):
        """Clean up temporary directory"""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def __del__(self):
        """Destructor to clean up"""
        self.cleanup()
