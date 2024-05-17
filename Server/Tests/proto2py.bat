
call C:\Users\User\anaconda3\Scripts\activate.bat
python --version
call conda activate invest_venv
python --version
python -m grpc_tools.protoc --proto_path=. --grpc_python_out=. --pyi_out=. --python_out=. say_yes.proto
pause